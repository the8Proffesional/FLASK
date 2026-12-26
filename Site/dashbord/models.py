from flask import Blueprint, render_template, redirect, url_for, request
from flask import session
from models import  MaterialType, Marque, Model
from extentions import db   

ModelMaterial = Blueprint('model_material', __name__, template_folder='templates')


@ModelMaterial.route('/manage_Models', methods=['GET', 'POST'])
def manage_Models():
    if 'user' not in session:
        return redirect(url_for('admin.admin')) 
    MaterialTypes = MaterialType.query.all()
    Marques = Marque.query.all()
    
    if request.method == 'POST':
        if 'TypeName1' in request.form and 'MarqueName1' not in request.form:
            selected_TypeMaterial = request.form.get('TypeName1', type=int)
            models = Model.query.filter_by(type_material_id=selected_TypeMaterial).all()
            return render_template('Manage_materials.html',  name=session['user'], TypeMaterials=MaterialTypes, Marques=Marques, models=models, submitted=True, selected_TypeMaterial=selected_TypeMaterial, selected_Marque=None)
        
        if 'MarqueName1' in request.form:
            selected_TypeMaterial = request.form.get('typeMaterial', type=int)
            print(selected_TypeMaterial)
            selected_Marque = request.form.get('MarqueName1', type=int)
            models = Model.query.filter_by(type_material_id=selected_TypeMaterial, marque_id=selected_Marque).all()
            return render_template('Manage_materials.html',  name=session['user'], TypeMaterials=MaterialTypes, Marques=Marques, models=models, submitted=True, selected_TypeMaterial=selected_TypeMaterial, selected_Marque=selected_Marque)
        
        if 'typeMaterial'  in request.form and 'MarqueMaterial'  in request.form:
            selected_TypeMaterial = request.form.get('typeMaterial', type=int)
            selected_Marque = request.form.get('MarqueMaterial', type=int)
            ModelName = request.form.get('ModelName')
            support = request.form.get('SupportName')
        
        
            new_model = Model(
                modelname=ModelName,
                type_material_id=selected_TypeMaterial,
                marque_id=selected_Marque,
                support_uri=support
            )
            db.session.add(new_model)
            db.session.commit()
            models = Model.query.filter_by(type_material_id=selected_TypeMaterial, marque_id=selected_Marque).all()
        
            return render_template('Manage_materials.html',  name=session['user'], TypeMaterials=MaterialTypes, Marques=Marques, models=models, submitted=True, selected_TypeMaterial=selected_TypeMaterial, selected_Marque=selected_Marque)
    return render_template('Manage_materials.html',  name=session['user'], TypeMaterials=MaterialTypes, Marques=Marques, submitted=False)

@ModelMaterial.route('/update_Model/<int:model_id>', methods=['GET', 'POST'])
def update_model(model_id):   
    if 'user' not in session:
        return redirect(url_for('admin.admin')) 
    model = Model.query.get_or_404(model_id)
    MaterialTypeName = MaterialType.query.get_or_404(model.type_material_id)
    MarqueName = Marque.query.get_or_404(model.marque_id)
    if request.method == 'POST':
        ModelName = request.form.get('ModelName')
        support = request.form.get('SupportName')
        model.modelname = ModelName
        model.support_uri = support
        db.session.commit()
        return redirect(url_for('model_material.manage_Models'))
    return render_template('update_Material.html', name=session['user'], model=model, MaterialTypeName=MaterialTypeName, MarqueName=MarqueName)


@ModelMaterial.route('/delete_Models/<int:model_id>', methods=['GET'])
def delete_model(model_id):
    if 'user' not in session:
        return redirect(url_for('admin.admin'))
    model = Model.query.get_or_404(model_id)
    db.session.delete(model)
    db.session.commit()
    return redirect(url_for('model_material.manage_Models'))