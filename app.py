from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# CONFIGURACIÓN MYSQL DOCKER
DB_USER = "admin"
DB_PASSWORD = "Admin12345"
DB_SERVER = "bd-proyecto2.cncyp7cuwrhz.us-east-1.rds.amazonaws.com"
DB_NAME = "control_materiales"

app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}?charset=utf8mb4"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# TABLA RECENSIONESÑ
class Recension(db.Model):
    __tablename__ = 'recensiones'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_number = db.Column(db.String(50), nullable=False)
    supplier = db.Column(db.String(150), nullable=False)
    material_name = db.Column(db.String(200), nullable=False)
    delivery_date = db.Column(db.Date, nullable=False)
    quantity_ok = db.Column(db.Boolean, nullable=False)
    packaging_status = db.Column(db.String(50), nullable=False)
    has_defects = db.Column(db.Boolean, nullable=False)
    final_status = db.Column(db.String(50), nullable=False)
    observations = db.Column(db.Text)

# TABLA LEADS (CLIENTES POTENCIALES)
class Lead(db.Model):
    __tablename__ = 'leads'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre_completo = db.Column(db.String(150), nullable=False)
    correo_electronico = db.Column(db.String(150), nullable=False, unique=True)
    telefono = db.Column(db.String(50), nullable=True)
    interes_servicio = db.Column(db.String(100), nullable=False)
    fecha_registro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

@app.route('/')
def landing_page():
    # Se cambia a index.html que es la página principal existente.
    return render_template('index.html')

@app.route('/servicios')
def servicios():
    return render_template('servicios.html')

@app.route('/repareciones')
def reparaciones():
    return render_template('repareciones.html')

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')

@app.route('/landing')
def old_landing_page():
    return render_template('landing.html')

@app.route('/formulario-recension')
def index():
    return render_template('index.html')

@app.route('/submit-recension', methods=['POST'])
def submit_recension():
    try:
        data = request.get_json()

        nueva_recension = Recension(
            order_number=data.get('order_number'),
            supplier=data.get('supplier'),
            material_name=data.get('material_name'),
            delivery_date=datetime.strptime(
                data.get('delivery_date'),
                '%Y-%m-%d'
            ).date(),
            quantity_ok=data.get('quantity_ok'),
            packaging_status=data.get('packaging_status'),
            has_defects=data.get('has_defects'),
            final_status=data.get('final_status'),
            observations=data.get('observations')
        )

        db.session.add(nueva_recension)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Registro guardado correctamente."
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/enviar-contacto', methods=['POST'])
def enviar_contacto():
    try:
        data = request.get_json()

        # Validar si el correo ya existe
        if Lead.query.filter_by(correo_electronico=data.get('email')).first():
            return jsonify({
                "status": "error",
                "message": "Este correo electrónico ya ha sido registrado."
            }), 400

        nuevo_lead = Lead(
            nombre_completo=data.get('name'),
            correo_electronico=data.get('email'),
            telefono=data.get('telefono'),
            interes_servicio=data.get('interes_servicio')
        )

        db.session.add(nuevo_lead)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Tus datos han sido registrados. ¡Gracias por contactarnos!"
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Hubo un error al registrar tus datos: {str(e)}"}), 500

if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
            print("Conexión a la base de datos exitosa y tablas verificadas.")
        except Exception as e:
            print("************************************************************")
            print("ADVERTENCIA: No se pudo conectar a la base de datos MySQL.")
            print("La aplicación se ejecutará, pero las funciones de base de datos (como guardar el formulario) fallarán.")
            print(f"Error: {e}")
            print("************************************************************")

    app.run(debug=True, host='0.0.0.0', port=5000)