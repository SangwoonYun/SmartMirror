# modules/today.py

import os

from config import MODULE_LAYOUT
from module import BaseModule


class TodayModule(BaseModule):
    """Today module that displays the current time with real-time updates and configurable styling.

    This module inherits from BaseModule and implements the render method to return
    an HTML formatted string. The style of the today (e.g., text size, font family) is
    configurable via the configuration file.
    """

    def __init__(self, name='today'):
        self._name = name

    @property
    def name(self):
        """Get the unique name of the module.

        Returns:
            str: The module's key in MODULE_LAYOUT ('today' by default).
        """
        return self._name

    def render(self):
        """
        Render the module's UI as an HTML string with real-time today updates and configurable
        style.

        Retrieves the text size and font family from the configuration and applies them
        as inline styles to the today container. Also includes a JavaScript snippet that
        updates the time every second.

        Returns:
            str: HTML content representing the today with real-time updates.
        """
        # Retrieve the today configuration
        today_config = MODULE_LAYOUT.get(self.name, {})
        date_format = today_config.get('date_format', '%Y-%m-%d')
        refresh_interval = today_config.get('refresh_interval', 100)
        options = today_config.get('options', {})
        style = ' '.join(f'{key}: {value};' for key, value in options.items())
        return self.render_template(
            f'{os.path.dirname(os.path.abspath(__file__))}/templates/base.html',
            name=self.name,
            style=style,
            date_format=date_format,
            refresh_interval=refresh_interval
        )


def get_module(name='today'):
    """Factory function to create and return an instance of TodayModule.

    Returns:
        TodayModule: An instance of TodayModule.
    """
    return TodayModule(name)

