# app.py
"""
Main Flask application for the Smart Mirror project.

This application dynamically loads modules based on the configuration in config.py
and renders them into the appropriate positions in the HTML template.
"""

from flask import Flask, abort, render_template, jsonify, send_from_directory
from dotenv import load_dotenv

from config import MODULE_LAYOUT
from module import load_modules

load_dotenv()


app = Flask(__name__)
loaded_modules = load_modules(MODULE_LAYOUT)


@app.route('/')
def index():
    """Render the main page with modules loaded as per configuration.

    Returns:
        str: Rendered HTML page.
    """
    modules_by_position = {}

    for mod_name, module in loaded_modules.items():
        try:
            rendered_html = module.render()
        except Exception:
            app.logger.exception("Failed to render module '%s'", mod_name)
            continue
        # Build inline style string based on configuration settings
        style = ''
        if 'width' in module.config:
            style += f'width: {module.config["width"]};'
        if 'height' in module.config:
            style += f' height: {module.config["height"]};'
        if 'display' in module.config:
            style += f' display: {module.config["display"]};'
        # Wrap the module's HTML in a container div with the inline style
        container_html = f"<div class='module' style='{style}'>{rendered_html}</div>"
        # Group module output by its configured position.
        position = module.config.get('position', 'default')
        modules_by_position.setdefault(position, []).append(container_html)
    return render_template('index.html', modules=modules_by_position)


@app.route('/api/<mod_name>')
def module_api(mod_name):
    """Return the API data of a module that implements an 'api' method."""
    module = loaded_modules.get(mod_name)
    if not hasattr(module, 'api'):
        abort(404)
    return jsonify(module.api())


@app.route('/modules/<path:filename>')
def serve_modules(filename):
    """Serve static files from the modules directory."""
    return send_from_directory('modules', filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
