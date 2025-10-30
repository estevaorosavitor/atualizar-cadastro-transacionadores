from flask import Flask
from config import Config
from controllers.login import login_bp
from controllers.associados import associados_bp

app = Flask(__name__, template_folder="views/templates", static_folder="views/static")

app.config.from_object(Config)

# Registra os controladores
app.register_blueprint(login_bp)
app.register_blueprint(associados_bp)

if __name__ == "__main__":
    app.run(
        debug=Config.DEBUG, 
        port=Config.PORTA,
        host=Config.HOST
        )
    

## typescript - biblioteca jquery --
## jquery mask -- biblioteca para mascaras (telefone e email)
## READEME.md
## Regex verificações backend