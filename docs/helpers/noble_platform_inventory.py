"""Verify previously skipped native nftables, worker and qcow2 JUnit cases."""

from .native_nft_preflight_vm import EXPECTED_CASES
from .noble_xray_inventory import main

GROUPS = {
    "NFT_WORKER": tuple(EXPECTED_CASES.items()),
    "QCOW": (("tests/test_noble_browser_image.py", 5),),
}


if __name__ == "__main__":
    raise SystemExit(main(GROUPS, __doc__))
