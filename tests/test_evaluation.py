"""Evaluation must not credit stale results or mix split timings."""
from evals.evaluate import answer_metrics


def test_metrics_scope_and_unfinished_results():
    truth = [{'question_id': 'A', 'answerable': False}]
    retained = {'generated': {}, 'evidence': []}
    answers = [
        {'question_data': {'question_id': 'A'}, 'status': 'processing',
         'result': retained, 'latency_seconds': 20},
        {'question_data': {'question_id': 'B'}, 'status': 'error',
         'latency_seconds': 900}]
    report = answer_metrics(truth, answers, {})
    assert report['terminal_errors'] == 0 and report['unfinished_or_missing'] == 1
    assert report['completed'] == 0
    assert report['provider_or_missing_errors'] == 1
    assert report['abstention_recall_including_failures'] == 0
    assert report['average_latency_seconds'] is None
    answers[0]['status'] = 'error'
    report = answer_metrics(truth, answers, {})
    assert report['average_latency_seconds'] == 20
    assert report['terminal_errors'] == 1 and report['unfinished_or_missing'] == 0
    assert report['processing_error_rate_over_finished_attempts'] == 1

    answers[0]['provider_status'] = 429
    assert answer_metrics(truth, answers, {})['provider_http_error_count'] == 1
