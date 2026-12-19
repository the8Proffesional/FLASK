from extentions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f"User('{self.name}', '{self.password}')"
    
class Arondissement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    arondissement = db.Column(db.String(25), unique=True, nullable=False)
    departement = db.relationship('Departement', backref='Departement', lazy=True)
    
    def __repr__(self):
        return f"Arondissement : {self.arondissement}"
    
class Departement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    departement = db.Column(db.String(25), unique=True, nullable=False)
    arondissement = db.Column(db.Integer, db.ForeignKey('arondissement.id'), nullable=False)

    def __repr__(self):
        return f"Departement : {self.departement} - Arondissement : {self.arondissement}"
    
class Utilisateur(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nomUtilisateur = db.Column(db.String(50), unique=True, nullable=False)
    Telephone = db.Column(db.String(20), nullable=True)
    departement = db.Column(db.Integer, db.ForeignKey('departement.id'), nullable=False)
    materials = db.relationship('Material', backref='utilisateur', lazy=True)
    Declarations = db.relationship('Declaration', backref='Declaration', lazy=True)

    def __repr__(self):
        return f"Nom : {self.nomUtilisateur} - Departement : {self.departement}"
    
class MaterialType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    typeMaterial = db.Column(db.String(50), unique=True, nullable=False)
    
    def __repr__(self):
        return f"Type Material : {self.typeMaterial}"
    
class Marque(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    MarqueName = db.Column(db.String(50), unique=True, nullable=False) 

    def __repr__(self):
        return f"Marque : {self.MarqueName}"

class Model(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    modelname = db.Column(db.String(50), unique=True, nullable=False)
    type_material_id = db.Column(db.Integer, db.ForeignKey('material_type.id'), nullable=False)
    marque_id = db.Column(db.Integer, db.ForeignKey('marque.id'), nullable=False)
    support_uri = db.Column(db.String(200), unique=False, nullable=True)

    def __repr__(self):
        return f"Model : {self.modelname} - Type Material ID : {self.type_material_id} - Marque ID : {self.marque_id}"

class OsVersions(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    os_version = db.Column(db.String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"OS Version : {self.os_version}"

class Officeversions(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    office_version = db.Column(db.String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"Office Version : {self.office_version}"

class Antivirus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    antivirus_name = db.Column(db.String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"Antivirus : {self.antivirus_name}"

class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(100), unique=True, nullable=False)
    inventaire_number = db.Column(db.String(10), unique=True, nullable=False)
    model_id = db.Column(db.Integer, db.ForeignKey('model.id'), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)
    os_version_id = db.Column(db.Integer, db.ForeignKey('os_versions.id'), nullable=True)
    office_version_id = db.Column(db.Integer, db.ForeignKey('officeversions.id'), nullable=True)
    antivirus_id = db.Column(db.Integer, db.ForeignKey('antivirus.id'), nullable=True)
    user = db.relationship('Utilisateur', backref='materials')
    Declarations = db.relationship('Declaration', backref='Declaration', lazy=True)
    
    def __repr__(self):
        return f"Material : {self.serial_number} - Model ID : {self.model_id} - Utilisateur ID : {self.utilisateur_id}"

class Declaration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date_dec = db.Column(db.DateTime, nullable=False)
    description_dec = db.Column(db.Text, nullable=False)
    date_inter = db.Column(db.DateTime, nullable=False)
    description = db.Column(db.Text, nullable=False)
    fg_id_user = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)
    fg_mat_id = db.Column(db.Integer, db.ForeignKey('material.id'), nullable=False)

    def __repr__(self):
        return f"Declaration : {self.date_dec} - {self.description_dec} - User ID : {self.fg_id_user} - Material ID : {self.fg_mat_id}"

