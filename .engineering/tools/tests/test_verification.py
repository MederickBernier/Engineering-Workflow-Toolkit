"""Real disposable Windows commands; permission sources are explicitly injected."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from ewt import output, process, storage
from ewt.checkpoint import bundle, checkpoint
from ewt.errors import Blocked, InvalidInput
from ewt.records import digest, load_json
from ewt.validation import RunValidator
from ewt.verification import fingerprint, verify
from support import RepositoryCase, SOURCE


class OutputTests(unittest.TestCase):
    def test_unittest_positive_zero_skipped_and_failure_summaries(self):
        cases = [(b'Ran 2 tests in 0.001s\n\nOK\n', 0, 'passed', 2),
                 (b'Ran 0 tests in 0.001s\n\nOK\n', 0, 'failed', 0),
                 (b'Ran 2 tests in 0.001s\n\nOK (skipped=2)\n', 0, 'failed', 0),
                 (b'Ran 2 tests in 0.001s\n\nFAILED (failures=1)\n', 0, 'failed', 1),
                 (b'Ran 2 tests in 0.001s\n\nOK\n', 1, 'failed', 2)]
        for raw, code, expected, passed in cases:
            with self.subTest(raw=raw, code=code):
                result, counts, _ = output.evaluate(raw, code, 'unittest', True)
                self.assertEqual(result, expected)
                self.assertEqual(counts['passed'], passed)
        for raw in (b'', b'Ran 1 test in 0.01s\nOK\nRan 1 test in 0.01s\nOK\n',
                    b'Ran 1 test in 0.01s\nOK (skipped=3)\n'):
            self.assertEqual(output.evaluate(raw, 0, 'unittest', True)[0], 'failed')
        self.assertIsNone(output.evaluate(b'Ran 1 test in 0.01s\nFAILED\n', 0, 'unittest', True)[1])

    def test_output_truncation_and_known_failure_never_pass(self):
        self.assertEqual(output.evaluate(b'', 0, 'exit-code', False, truncated=True)[0], 'failed')
        self.assertEqual(output.evaluate(b'FAILED (errors=1)\n', 0, 'exit-code', False)[0], 'failed')
        self.assertEqual(output.evaluate(b'', 0, 'exit-code', False)[0], 'passed')

    def test_sanitize_terminal_sequences_secrets_and_invalid_utf8(self):
        raw = b'\x1b[31mhello\x1b[0m\x00\xff password=hidden Authorization: Bearer tok\nMY-LITERAL\n'
        text = output.sanitize(raw, ['MY-LITERAL'])
        self.assertNotIn('hidden', text)
        self.assertNotIn('tok', text)
        self.assertNotIn('MY-LITERAL', text)
        self.assertNotIn('\x1b', text)
        self.assertIn('hello', text)
        self.assertNotIn('\u009b', output.sanitize('\u009b31mcontrol'))
        self.assertNotIn('SECRET-PREF', output.sanitize(b'log SECRET-PREF', ['SECRET-PREFIX-TAIL'], incomplete=True))


@unittest.skipUnless(os.name == 'nt', 'Windows Job Object adapter only; Unix execution unverified')
class VerificationTests(RepositoryCase):
    def prepare(self, script="print('Ran 1 test in 0.001s\\n\\nOK')", *, requires_tests=True, timeout=3, candidate=True, argv=None):
        self.policy['checks']['unit'].update(argv=argv or [sys.executable, '-c', script], timeout_seconds=timeout, requires_tests=requires_tests)
        self.save('.engineering/policy.json', self.policy)
        self.make_candidate()
        self.state['approvals'] = [{'gate': 'plan', 'subject': 'implementation-plan', 'digest': self.state['plan_digest'],
                                    'outcome': 'approved', 'actor': 'policy', 'at': self.state['updated_at'],
                                    'source_ref': 'repo:.engineering/policy.json#/tiers/T2'}]
        if not candidate:
            self.state.update(current_phase='plan', completed_phases=['intake','discovery','impact'], candidate=None)
        self.flush_state()
        validator = RunValidator(self.repo, self.run_id, managed=False)
        self.assertEqual(validator.validate(), [])
        decision = {'schema_version': '0.1.0', 'run_id': self.run_id, 'sequence': self.state['sequence'],
                    'state_digest': digest(self.state), 'action': 'adopt-current', 'actor': 'owner', 'at': storage.now(),
                    'origin': 'Injected adoption decision for disposable test', 'reason': 'Fixture only',
                    'bundle_digest': digest(bundle(validator))}
        self.run_save('sources/adopt.json', decision)
        self.run_save('proposal.json', self.state)
        self.state = checkpoint(self.repo, self.run_id, self.state['sequence'], 'proposal.json', adopt_current='sources/adopt.json')
        return self.permit(stage='candidate' if candidate else 'baseline')

    def permit(self, stage='candidate', **changes):
        validator = RunValidator(self.repo, self.run_id)
        state = validator.state
        data = {'schema_version': '0.1.0', 'run_id': self.run_id, 'sequence': state['sequence'], 'state_digest': digest(state),
                'plan_digest': state['plan_digest'], 'check_id': 'unit', 'stage': stage, 'snapshot': digest(fingerprint(validator)),
                **{key: self.policy['checks']['unit'][key] for key in ('argv','cwd','timeout_seconds')},
                'actor': 'owner', 'at': storage.now(), 'origin': 'Injected host permission, not a live authorization',
                'allowed': True, 'effects': 'Disposable local process and ignored EWT records only',
                'adapter': 'unittest' if self.policy['checks']['unit']['requires_tests'] else 'exit-code',
                'max_output_bytes': 4096, 'redact_values': [], **changes}
        filename = f'sources/host-{state["sequence"]}.json'
        self.run_save(filename, data)
        return filename

    def execute(self, filename, **kwargs):
        return verify(self.repo, self.run_id, 'unit', permission_file=filename, **kwargs)

    def test_actual_positive_check_commits_once_and_repeated_attempt_is_latest(self):
        self.write('tests/test_unit.py', 'import unittest\nclass ActualTest(unittest.TestCase):\n    def test_actual(self):\n        self.assertEqual(2+2,4)\n')
        permit = self.prepare(argv=[sys.executable,'-m','unittest','discover','-s','tests'])
        sequence = self.state['sequence']
        first = self.execute(permit)
        self.assertEqual((first['result'], first['counts']['passed']), ('passed', 1))
        self.assertEqual(load_json(self.run/'state.json')['sequence'], sequence+1)
        second = self.execute(self.permit())
        evidence = load_json(self.run/'evidence.json')
        self.assertEqual(evidence['checks'], [first, second])
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(self.errors(), [])
        with self.assertRaises(Blocked):
            self.execute(permit)

    def test_real_failure_zero_tests_and_false_zero_exit_are_durable(self):
        for script in ("print('failure');raise SystemExit(3)",
                       "print('Ran 0 tests in 0.001s\\n\\nOK')",
                       "print('Ran 1 test in 0.001s\\n\\nFAILED (failures=1)')"):
            # Separate test fixtures are not needed: preserve a fresh independent
            # repository for each command by using subTest's explicit setup cleanup.
            with self.subTest(script=script):
                if (self.run/'.ewt').exists():
                    self.doCleanups()
                    self.setUp()
                result = self.execute(self.prepare(script))
                self.assertEqual(result['result'], 'failed')
                self.assertEqual(load_json(self.run/'evidence.json')['checks'][-1], result)
                self.assertEqual(self.errors(), [])

    def test_deliberate_skip_and_missing_runner_have_null_exit_and_no_execution(self):
        permit = self.prepare("from pathlib import Path;Path('SHOULD-NOT-EXIST').write_text('bad')", requires_tests=False)
        result = self.execute(permit, skip_reason='Injected unavailable environment decision')
        self.assertEqual((result['result'], result['exit_code']), ('skipped', None))
        self.assertFalse((self.repo/'SHOULD-NOT-EXIST').exists())

    def test_missing_runner_is_recorded_as_unavailable(self):
        permit = self.prepare(requires_tests=False, argv=['ewt-nonexistent-runner-7391.exe'])
        result = self.execute(permit)
        self.assertEqual((result['result'], result['exit_code']), ('unavailable', None))
        self.assertEqual(self.errors(), [])

    def test_timeout_is_durable(self):
        permit = self.prepare('import time;time.sleep(10)', requires_tests=False, timeout=1)
        result = self.execute(permit)
        self.assertEqual(result['result'], 'timed_out')
        self.assertEqual(self.errors(), [])

    def test_policy_arguments_are_not_interpolated_by_a_shell(self):
        literal = '$(not-a-command) & echo injected > escape.txt'
        permit = self.prepare(requires_tests=False, argv=[sys.executable,'-c','import sys;print(sys.argv[1])',literal])
        result = self.execute(permit)
        self.assertEqual(result['result'], 'passed')
        self.assertIn(literal, load_json(self.run/result['log_ref'])['output'])
        self.assertFalse((self.repo/'escape.txt').exists())

    def test_permission_is_required_denied_or_stale_receipt_prevents_launch(self):
        self.prepare(requires_tests=False)
        with self.assertRaisesRegex(Blocked, 'host-permission'):
            verify(self.repo, self.run_id, 'unit')
        for changes in ({'allowed': False}, {'sequence': 0}, {'actor': 'untrusted'}):
            with self.subTest(changes=changes), self.assertRaises(Blocked):
                self.execute(self.permit(**changes))
        self.assertFalse((self.run/'observations').exists())
        filename = self.permit()
        def revoke(stage):
            if stage == 'intent_written':
                receipt = load_json(self.run/filename)
                receipt['allowed'] = False
                self.run_save(filename, receipt)
        with patch('ewt.verification.process.run') as launch:
            with self.assertRaisesRegex(Blocked, 'receipt changed'):
                self.execute(filename, _fault=revoke)
            launch.assert_not_called()

    def test_candidate_drift_preserves_failed_observation_and_blocks_old_pass(self):
        permit = self.prepare()
        def drift(stage):
            if stage == 'executed':
                self.write('src/mod.py', 'value = 99\n')
        with self.assertRaisesRegex(Blocked, 'stale observation'):
            self.execute(permit, _fault=drift)
        records = list(self.run.glob('observations/*/result.json'))
        self.assertEqual(len(records), 1)
        observation = load_json(records[0])
        self.assertEqual(observation['check']['result'], 'failed')
        self.assertFalse(observation['stable'])
        self.write('src/mod.py', 'value = 2\n')
        self.assertInvalid('uncommitted observation')

    def test_interrupted_attempt_and_failed_state_replace_are_not_lost(self):
        permit = self.prepare()
        def interrupt(stage):
            if stage == 'intent_written':
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.execute(permit, _fault=interrupt)
        self.assertTrue(list(self.run.glob('observations/*/intent.json')))
        self.assertInvalid('interrupted attempt')

    def test_failure_after_observation_requires_reconciliation_without_rerun(self):
        permit = self.prepare()
        old = (self.run/'state.json').read_bytes()
        def interrupt(stage):
            if stage == 'evidence_written':
                raise OSError('Injected write interruption')
        with self.assertRaisesRegex(OSError, 'Injected'):
            self.execute(permit, _fault=interrupt)
        self.assertEqual((self.run/'state.json').read_bytes(), old)
        proposal = next(self.run.glob('observations/*/state.next.json')).relative_to(self.run).as_posix()
        checkpoint(self.repo, self.run_id, self.state['sequence'], proposal)
        self.assertEqual(len(load_json(self.run/'evidence.json')['checks']), 1)
        self.assertEqual(self.errors(), [])

    def test_sanitized_bounded_output_is_persisted_and_overflow_cannot_pass(self):
        permit = self.prepare("print('SECRET-LITERAL\\npassword=hunter2\\n'+'x'*10000)", requires_tests=False)
        data = load_json(self.run/permit)
        data['redact_values'] = ['SECRET-LITERAL']
        self.run_save(permit, data)
        result = self.execute(permit)
        log = load_json(self.run/result['log_ref'])
        self.assertEqual(result['result'], 'failed')
        self.assertTrue(log['truncated'])
        self.assertNotIn('SECRET-LITERAL', log['output'])
        self.assertNotIn('hunter2', log['output'])
        self.assertLess(len(log['output']), 4200)

    def test_baseline_is_observed_separately_and_does_not_assess_criteria(self):
        result = self.execute(self.prepare(candidate=False), stage='baseline')
        self.assertEqual((result['stage'], result['result']), ('baseline', 'passed'))
        self.assertEqual(load_json(self.run/'evidence.json')['criteria'], [])
        self.assertIsNone(load_json(self.run/'state.json')['candidate'])


@unittest.skipUnless(os.name == 'nt', 'Windows process-tree tests')
class ProcessTests(RepositoryCase):
    def test_timeout_kills_real_descendant_before_it_can_write(self):
        marker = self.repo/'late.txt'
        child = f"import time;from pathlib import Path;time.sleep(2);Path({str(marker)!r}).write_text('escaped')"
        parent = f"import subprocess,sys,time;subprocess.Popen([sys.executable,'-c',{child!r}]);time.sleep(10)"
        result = process.run([sys.executable,'-c',parent], self.repo, 0.4, 4096)
        self.assertEqual(result['kind'], 'timed_out')
        time.sleep(2.1)
        self.assertFalse(marker.exists())

    def test_natural_parent_exit_with_live_child_fails_and_cleans_up(self):
        child = "import time;time.sleep(10)"
        parent = f"import subprocess,sys;subprocess.Popen([sys.executable,'-c',{child!r}])"
        result = process.run([sys.executable,'-c',parent], self.repo, 3, 4096)
        self.assertEqual(result['kind'], 'failed')
        self.assertIn('descendants', result['reason'])

    def test_controlled_interrupt_closes_job_and_batch_launchers_are_rejected(self):
        def interrupt(_):
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            process.run([sys.executable,'-c','import time;time.sleep(10)'], self.repo, 3, 4096, _started=interrupt)
        with self.assertRaises(InvalidInput):
            process.run(['arbitrary.cmd','&bad'], self.repo, 3, 4096)

    def test_assignment_failure_never_launches_policy_command(self):
        marker = self.repo/'must-not-run.txt'
        script = f"from pathlib import Path;Path({str(marker)!r}).write_text('bad')"
        with patch.object(process.Job, 'assign', side_effect=OSError('Injected job assignment failure')):
            with self.assertRaises(OSError):
                process.run([sys.executable,'-c',script], self.repo, 3, 4096)
        self.assertFalse(marker.exists())

    def test_abrupt_runner_death_closes_job_and_kills_descendants(self):
        signal, late = self.repo/'started.txt', self.repo/'late.txt'
        child = f"import time;from pathlib import Path;time.sleep(2);Path({str(late)!r}).write_text('escaped')"
        command = f"import subprocess,sys,time;from pathlib import Path;subprocess.Popen([sys.executable,'-c',{child!r}]);Path({str(signal)!r}).write_text('started');time.sleep(10)"
        script = f"import sys;from pathlib import Path;sys.path.insert(0,{str(SOURCE/'.engineering/tools')!r});from ewt.process import run;run([sys.executable,'-c',{command!r}],Path({str(self.repo)!r}),15,4096)"
        runner = subprocess.Popen([sys.executable,'-c',script], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                  creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline = time.monotonic()+8
            while not signal.exists() and time.monotonic()<deadline and runner.poll() is None:
                time.sleep(0.02)
            self.assertTrue(signal.exists(), 'policy command did not reach the barrier')
            runner.kill()
            runner.communicate(timeout=5)
            time.sleep(2.1)
            self.assertFalse(late.exists())
        finally:
            if runner.poll() is None:
                runner.kill()
            runner.communicate(timeout=5)
