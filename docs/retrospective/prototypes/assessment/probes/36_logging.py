import logging
import sys

log = logging.getLogger("app")

def main() -> None:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s %(message)s")
    log.info("started %d", 3)
    log.debug("hidden")
    log.warning("careful: %s", "x")

main()
