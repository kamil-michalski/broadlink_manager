import importlib
import json
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import ModuleType


INTEGRATION_PATH = Path(__file__).parents[1] / "custom_components" / "broadlink_manager"
PACKAGE_NAME = "broadlink_manager_tests"
package = ModuleType(PACKAGE_NAME)
package.__path__ = [str(INTEGRATION_PATH)]
sys.modules[PACKAGE_NAME] = package
store = importlib.import_module(f"{PACKAGE_NAME}.store")
identity = importlib.import_module(f"{PACKAGE_NAME}.identity")


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_dir = Path(self.temp_dir.name)
        self.storage_file = self.storage_dir / "broadlink_remote_aabbccddeeff_codes"
        self.mac = "AA:BB:CC:DD:EE:FF"
        self.metadata = {
            "version": 1,
            "minor_version": 1,
            "key": "broadlink_remote_aabbccddeeff_codes",
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_storage(self, data):
        self.storage_file.write_text(
            json.dumps({**self.metadata, "data": data}),
            encoding="utf-8",
        )

    def read_storage(self):
        return json.loads(self.storage_file.read_text(encoding="utf-8"))

    def test_rename_preserves_storage_metadata_and_command_data(self):
        self.write_storage({"TV": {"power": "IR_CODE"}})

        self.assertTrue(store.rename_command(
            str(self.storage_dir), self.mac, "TV", "power", "on"
        ))

        saved = self.read_storage()
        self.assertEqual(self.metadata, {key: saved[key] for key in self.metadata})
        self.assertEqual(saved["data"], {"TV": {"on": "IR_CODE"}})

    def test_mutations_are_serialized_for_a_storage_file(self):
        commands = {f"command_{index}": f"CODE_{index}" for index in range(8)}
        self.write_storage({"TV": commands})

        def rename(index):
            return store.rename_command(
                str(self.storage_dir),
                self.mac,
                "TV",
                f"command_{index}",
                f"renamed_{index}",
            )

        with ThreadPoolExecutor(max_workers=8) as executor:
            results = list(executor.map(rename, range(8)))

        self.assertTrue(all(results))
        self.assertEqual(
            set(self.read_storage()["data"]["TV"]),
            {f"renamed_{index}" for index in range(8)},
        )
        self.assertEqual(list(self.storage_dir.glob("*.tmp")), [])

    def test_invalid_json_is_not_overwritten_by_mutation(self):
        original = '{"data":'
        self.storage_file.write_text(original, encoding="utf-8")

        self.assertFalse(store.delete_device(str(self.storage_dir), self.mac, "TV"))
        self.assertEqual(self.storage_file.read_text(encoding="utf-8"), original)

    def test_malformed_storage_shape_is_not_exposed_or_overwritten(self):
        original = json.dumps({**self.metadata, "data": ["invalid"]})
        self.storage_file.write_text(original, encoding="utf-8")

        self.assertEqual(store.read_codes(str(self.storage_file)), {})
        self.assertFalse(store.delete_device(str(self.storage_dir), self.mac, "TV"))
        self.assertEqual(self.storage_file.read_text(encoding="utf-8"), original)

    def test_listing_skips_invalid_storage_without_crashing(self):
        self.storage_file.write_text("not-json", encoding="utf-8")

        remotes = store.list_devices(str(self.storage_dir))

        self.assertEqual(len(remotes), 1)
        self.assertEqual(remotes[0]["devices"], [])
        self.assertEqual(remotes[0]["mac"], self.mac)

    def test_name_validation_rejects_newlines_and_overlong_names(self):
        self.assertIsNotNone(store.validate_name("power\n"))
        self.assertIsNotNone(store.validate_name("x" * 65))
        self.assertIsNone(store.validate_name("TV power_1-ąćę"))

    def test_existing_entity_and_device_identifier_formats_are_unchanged(self):
        device_id = identity.device_identifier("aabbccddeeff", "TV A")

        self.assertEqual(device_id, "aabbccddeeff_tv_a")
        self.assertEqual(
            identity.command_unique_id("aabbccddeeff", "TV A", "Power-Up"),
            "broadlink_manager_aabbccddeeff_tv_a_power_up",
        )


if __name__ == "__main__":
    unittest.main()
