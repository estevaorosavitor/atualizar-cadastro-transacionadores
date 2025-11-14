from flask import Flask
from config import Config
from controllers.login import login_bp
from controllers.associados import associados_bp
from controllers.editar import editar_bp

app = Flask(__name__, template_folder="views/templates", static_folder="views/static")

app.config.from_object(Config)

# Torna o valor DEBUG disponível em todos os templates
@app.context_processor
def inject_debug_flag():
    return dict(debug_mode=app.config['DEBUG'])

# Registra os controladores
app.register_blueprint(login_bp)
app.register_blueprint(associados_bp)
app.register_blueprint(editar_bp)

if __name__ == "__main__":
    app.run(
        debug=Config.DEBUG, 
        port=Config.PORTA,
        host=Config.HOST
        )
