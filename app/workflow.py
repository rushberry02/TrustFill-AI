"""Six explicit LangGraph nodes; at most one evidence-validation regeneration."""
from typing import TypedDict
from langgraph.graph import StateGraph, END
from app import llm
from app.validation import validate, citation_problem
from app.confidence import assess
from app.retrieval import retrieve
from app.retrieval import fuse

class State(TypedDict, total=False):
    question: str
    kb_id: str
    chunks: list[dict]
    evidence: list[dict]
    rankings: dict
    answer: object
    verification: object
    issues: list[str]
    attempts: int
    confidence: dict
    citation_issues: list[str]
    result: dict

def run_question(question: str, kb_id: str, chunks: list[dict], save=lambda result: None) -> dict:
    def retrieve_node(s):
        rankings = retrieve(s['question'], s['chunks'], s['kb_id'])
        return {'rankings': rankings, 'evidence': rankings['evidence'], 'attempts': 0, 'issues': []}
    def generate_node(s):
        return {'answer': llm.generate(s['question'], s['evidence'], s['issues']), 'attempts': s['attempts']+1}
    def validate_node(s):
        chunks = {c['chunk_id']: c for c in s['evidence']}
        citation_issues = [problem for c in s['answer'].citations
                           if (problem := citation_problem(c.model_dump(), chunks, s['kb_id']))]
        issues = validate(s['answer'], s['evidence'], s['kb_id'])
        if not s['answer'].question_parts:
            issues.append('Enumerate the requested question components in question_parts.')
        verification = llm.verify(s['question'], s['answer'], s['evidence'])
        issues.extend(verification.issues)
        if not verification.claims_supported:
            issues.extend([] if verification.issues else ['Semantic verification rejected claims.'])
        return {'issues': sorted(set(issues)), 'citation_issues': citation_issues, 'verification': verification}
    def confidence_node(s):
        return {'confidence': assess(s['answer'], s['evidence'], s['issues'], s['verification'], s['citation_issues'])}
    def route_node(s):
        if s['answer'].answerability == 'partially_supported' and s['answer'].missing_information and s['attempts'] < 2:
            # One bounded follow-up search using missing parts; no autonomous decomposition loop.
            expanded = retrieve(s['question']+' '+ ' '.join(s['answer'].missing_information)[:500], s['chunks'], s['kb_id'])
            evidence = fuse(s['evidence'], expanded['evidence'], 12)
            return {'evidence': evidence, 'issues': s['issues'] + ['Recheck these missing parts: '+
                    '; '.join(s['answer'].missing_information)], 'rankings': dict(s['rankings'], expansion=expanded)}
        return {}
    def save_node(s):
        result = {'generated': s['answer'].model_dump(), 'confidence': s['confidence'], 'issues': s['issues'],
                  'verification': s['verification'].model_dump(), 'rankings': s['rankings'], 'evidence': s['evidence']}
        save(result)
        return {'result': result}
    graph = StateGraph(State)
    for name, function in [('retrieve', retrieve_node), ('generate', generate_node), ('validate', validate_node),
                           ('confidence', confidence_node), ('route', route_node), ('save', save_node)]:
        graph.add_node(name, function)
    graph.set_entry_point('retrieve')
    graph.add_edge('retrieve', 'generate')
    graph.add_edge('generate', 'validate')
    graph.add_edge('validate', 'confidence')
    graph.add_edge('confidence', 'route')
    graph.add_conditional_edges('route', lambda s: 'generate' if s['issues'] and s['attempts'] < 2 else 'save')
    graph.add_edge('save', END)
    return graph.compile().invoke({'question': question, 'kb_id': kb_id, 'chunks': chunks})['result']
