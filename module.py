# module.py

import importlib
import logging
from pathlib import Path

from jinja2 import Template

logger = logging.getLogger(__name__)

MODULES_DIR = Path(__file__).parent / 'modules'


class BaseModule:
    """Base class for modules.

    A module is a folder `modules/<package>/` containing `templates/base.html` and, only if
    it needs Python code or default settings, a `module.py` with a BaseModule subclass.

    Subclasses may define:
        - defaults: Default settings, overridden by the module's entry in config.py.
        - api(): Return JSON-serializable data, served at `/api/<instance_name>`.
    """

    defaults = {}

    def __init__(self, instance_name, config):
        """
        Args:
            instance_name (str): The module's key in MODULE_LAYOUT.
            config (dict): The module's settings in MODULE_LAYOUT.
        """
        self.instance_name = instance_name
        self.config = {**self.defaults, **config}
        self.directory = MODULES_DIR / config.get('module', instance_name)

    def render(self):
        """Render `templates/base.html` as an HTML string.

        Every setting is available in the template by its name, along with:
            - instance_name: The module's key in MODULE_LAYOUT.
            - api_url: URL serving the result of api().
            - style: Inline CSS built from the 'options' setting.
        """
        template_path = self.directory / 'templates' / 'base.html'
        options = self.config.get('options', {})
        return Template(template_path.read_text(encoding='utf-8')).render({
            **self.config,
            'instance_name': self.instance_name,
            'api_url': f'/api/{self.instance_name}',
            'style': ' '.join(f'{key}: {value};' for key, value in options.items()),
        })


def load_module(instance_name, config):
    """Create the module instance for a single MODULE_LAYOUT entry."""
    package = config.get('module', instance_name)
    if not (MODULES_DIR / package / 'module.py').exists():
        return BaseModule(instance_name, config)  # Template-only module

    python_module = importlib.import_module(f'modules.{package}.module')
    for value in vars(python_module).values():
        # Skip imported classes such as BaseModule itself.
        if (
            isinstance(value, type)
            and issubclass(value, BaseModule)
            and value.__module__ == python_module.__name__
        ):
            return value(instance_name, config)
    raise TypeError(f'modules/{package}/module.py does not define a BaseModule subclass')


def load_modules(layout):
    """Load all enabled modules, skipping (and logging) the ones that fail.

    Returns:
        dict[str, BaseModule]: Module instances by instance name.
    """
    modules = {}
    for instance_name, config in layout.items():
        if not config.get('enabled', True):
            continue
        try:
            modules[instance_name] = load_module(instance_name, config)
        except Exception:
            logger.exception("Failed to load module '%s'", instance_name)
    return modules
