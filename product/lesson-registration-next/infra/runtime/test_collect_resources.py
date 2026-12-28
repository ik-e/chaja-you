import unittest
from unittest.mock import patch

import collect_resources as collector


class ResourceCollectorTest(unittest.TestCase):
    def test_unavailable_samples_are_not_invented(self):
        with patch.object(collector, "host", side_effect=OSError), patch.object(
            collector, "container", side_effect=OSError
        ):
            sample = collector.collect()
        self.assertIn('chaja_resource_collection_success{service="host"} 0', sample)
        self.assertIn('chaja_resource_collection_success{service="api"} 0', sample)
        self.assertNotIn('chaja_container_memory_bytes{service=', sample)
        self.assertIn('chaja_resource_collection_timestamp_seconds ', sample)

    def test_stopped_container_only_emits_running_zero(self):
        lines = []
        with patch.object(collector.subprocess, "check_output", return_value="0") as inspect:
            collector.container(lines, "api", collector.SERVICES["api"])
        self.assertEqual(lines, ['chaja_container_running{service="api"} 0'])
        self.assertEqual(
            inspect.call_args.args[0],
            ["/usr/bin/docker", "inspect", "--format", "{{.State.Pid}}", collector.SERVICES["api"]],
        )

    def test_failed_partial_samples_are_withheld(self):
        def partial(lines, service, name):
            collector.metric(lines, "chaja_container_memory_bytes", 100, service=service)
            raise OSError()

        with patch.object(collector, "host", return_value=None), patch.object(collector, "container", side_effect=partial):
            sample = collector.collect()
        self.assertNotIn("chaja_container_memory_bytes{", sample)


if __name__ == "__main__":
    unittest.main()
