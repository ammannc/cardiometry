import os, sys, logging, configparser
from pydicom import config as pydicom_conf
from typing import Annotated

module_root = sys.modules['cardiometry'].__path__[0]

class ReadOnlyConfigParser(configparser.ConfigParser):
    def set(self, section, option, value=None):
        raise PermissionError('Updates are not allowed – config is read-only.')

config = ReadOnlyConfigParser()
config.read(os.path.join(module_root, 'config.ini'))

OffsetType = tuple[
    Annotated[float, 'endocardial'],
    Annotated[float, 'epicardial'],
]

default_offset: OffsetType = (
    float(config['MAPPING']['OffsetEndo']),
    float(config['MAPPING']['OffsetEpi']),
)

pydicom_conf.settings.reading_validation_mode = (
    getattr(pydicom_conf, config['LOGGING']['DicomValidation'], pydicom_conf.WARN)
)


# ANSI
BOLD_RED = "\x1b[1;31m"
YELLOW = "\x1b[0;33m"
RESET = "\x1b[0m"

class ColorFormatter(logging.Formatter):
    def format(self, record):
        msg = super().format(record)
        if record.levelno >= logging.ERROR:
            return f"{BOLD_RED}{msg}{RESET}"
        if record.levelno == logging.WARNING:
            return f"{YELLOW}{msg}{RESET}"
        return msg

logger = logging.getLogger('cardiometry')
logger.setLevel(config['LOGGING']['Level'])

ch = logging.StreamHandler()
ch.setFormatter(ColorFormatter('%(name)s:%(levelname)s - %(message)s'))
logger.addHandler(ch)

log_file = config['LOGGING'].get('LogFile', '').strip()
if log_file:
    log_file = os.path.expanduser(log_file)
    os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
    fh = logging.FileHandler(log_file, delay=True)
    fh.setFormatter(logging.Formatter('%(asctime)s %(name)s:%(levelname)s - %(message)s'))
    logger.addHandler(fh)

if int(config['DEFAULT']['IgnorePapillaryMuscles']):
    logger.info('Papillary muscles will be ignored by configuration')