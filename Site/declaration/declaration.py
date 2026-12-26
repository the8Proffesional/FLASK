from datetime import datetime, timedelta
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from extentions import db
from models import (
    Arondissement,
    Antivirus,
    Declaration,
    Departement,
    Marque,
    Material,
    MaterialType,
    Model,
    Officeversions,
    OsVersions,
    Utilisateur,
)

declaration = Blueprint('declaration', __name__, template_folder='templates')


def _get_material_context(material_id):
    material = Material.query.get_or_404(material_id)
    model = Model.query.get(material.model_id)
    type_material = MaterialType.query.get(model.type_material_id) if model else None
    marque = Marque.query.get(model.marque_id) if model else None
    utilisateur = Utilisateur.query.get(material.utilisateur_id)
    departement = Departement.query.get(utilisateur.departement) if utilisateur else None
    arrondissement = Arondissement.query.get(departement.arondissement) if departement else None
    os_version = OsVersions.query.get(material.os_version_id) if material.os_version_id else None
    office_version = Officeversions.query.get(material.office_version_id) if material.office_version_id else None
    antivirus = Antivirus.query.get(material.antivirus_id) if material.antivirus_id else None

    return {
        'material': material,
        'model': model,
        'type_material': type_material,
        'marque': marque,
        'utilisateur': utilisateur,
        'departement': departement,
        'arrondissement': arrondissement,
        'os_version': os_version,
        'office_version': office_version,
        'antivirus': antivirus,
    }


@declaration.route('/ajout_declaration/<int:material_id>', methods=['GET', 'POST'])
def ajout_declaration(material_id):
    context = _get_material_context(material_id)

    if request.method == 'POST':
        description_dec = request.form.get('description_dec', '').strip()
        if not description_dec:
            return render_template(
                'ajout_declaration.html',
                error="Veuillez saisir une description de la panne.",
                **context,
            )

        new_declaration = Declaration(
            date_dec=datetime.now(),
            description_dec=description_dec,
            date_inter=None,
            description=None,
            fg_id_user=context['utilisateur'].id,
            fg_mat_id=context['material'].id,
        )
        db.session.add(new_declaration)
        db.session.commit()

        return render_template(
            'ajout_declaration.html',
            success="La déclaration de panne a été enregistrée avec succès.",
            **context,
        )

    return render_template('ajout_declaration.html', **context)


@declaration.route('/declarations', methods=['GET'])
def list_declarations():
    if 'user' not in session:
        return redirect(url_for('admin.admin'))

    show_all = request.args.get('all') == '1'
    selected_date = request.args.get('date_dec', '').strip()
    selected_status = request.args.get('status', '').strip()
    if selected_status not in ('pending', 'done'):
        selected_status = ''

    if not show_all and not selected_date:
        selected_date = datetime.now().strftime('%Y-%m-%d')

    query = Declaration.query

    if not show_all and selected_date:
        try:
            start_dt = datetime.strptime(selected_date, '%Y-%m-%d')
            end_dt = start_dt + timedelta(days=1)
            query = query.filter(Declaration.date_dec >= start_dt, Declaration.date_dec < end_dt)
        except ValueError:
            selected_date = datetime.now().strftime('%Y-%m-%d')
            start_dt = datetime.strptime(selected_date, '%Y-%m-%d')
            end_dt = start_dt + timedelta(days=1)
            query = query.filter(Declaration.date_dec >= start_dt, Declaration.date_dec < end_dt)
    elif show_all:
        selected_date = ''

    if selected_status == 'pending':
        query = query.filter(Declaration.date_inter.is_(None))
    elif selected_status == 'done':
        query = query.filter(Declaration.date_inter.isnot(None))

    declarations_db = query.order_by(Declaration.date_dec.desc()).all()
    declarations_list = []

    for dec in declarations_db:
        utilisateur = Utilisateur.query.get(dec.fg_id_user)
        departement = Departement.query.get(utilisateur.departement) if utilisateur else None
        arrondissement = Arondissement.query.get(departement.arondissement) if departement else None
        material = Material.query.get(dec.fg_mat_id)
        model = Model.query.get(material.model_id) if material else None
        type_material = MaterialType.query.get(model.type_material_id) if model else None
        marque = Marque.query.get(model.marque_id) if model else None

        declarations_list.append({
            'declaration': dec,
            'utilisateur': utilisateur,
            'departement': departement,
            'arrondissement': arrondissement,
            'material': material,
            'model': model,
            'type_material': type_material,
            'marque': marque,
        })

    return render_template(
        'liste_declarations.html',
        name=session['user'],
        declarations=declarations_list,
        selected_date=selected_date,
        selected_status=selected_status,
        show_all=show_all,
    )


def _redirect_kwargs_from_form():
    selected_date = request.form.get('selected_date', '').strip()
    selected_status = request.form.get('selected_status', '').strip()
    show_all = request.form.get('show_all') == '1'
    kwargs = {}
    if show_all:
        kwargs['all'] = '1'
    elif selected_date:
        kwargs['date_dec'] = selected_date
    if selected_status in ('pending', 'done'):
        kwargs['status'] = selected_status
    return kwargs


@declaration.route('/declarations/<int:declaration_id>/intervention', methods=['POST'])
def add_intervention(declaration_id):
    if 'user' not in session:
        return redirect(url_for('admin.admin'))

    dec = Declaration.query.get_or_404(declaration_id)
    date_inter_str = request.form.get('date_inter', '').strip()
    description = request.form.get('description', '').strip()
    redirect_kwargs = _redirect_kwargs_from_form()

    if not date_inter_str or not description:
        flash("Veuillez renseigner la date et la description de l'intervention.", 'danger')
        return redirect(url_for('declaration.list_declarations', **redirect_kwargs))

    date_inter = None
    for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d'):
        try:
            date_inter = datetime.strptime(date_inter_str, fmt)
            break
        except ValueError:
            continue

    if date_inter is None:
        flash("Format de date d'intervention invalide.", 'danger')
        return redirect(url_for('declaration.list_declarations', **redirect_kwargs))

    dec.date_inter = date_inter
    dec.description = description
    db.session.commit()
    flash("L'intervention a été enregistrée avec succès.", 'success')
    return redirect(url_for('declaration.list_declarations', **redirect_kwargs))


@declaration.route('/declarations/<int:declaration_id>/intervention/reset', methods=['POST'])
def reset_intervention(declaration_id):
    if 'user' not in session:
        return redirect(url_for('admin.admin'))

    dec = Declaration.query.get_or_404(declaration_id)
    redirect_kwargs = _redirect_kwargs_from_form()

    dec.date_inter = None
    dec.description = None
    db.session.commit()
    flash("L'intervention a été réinitialisée.", 'info')
    return redirect(url_for('declaration.list_declarations', **redirect_kwargs))
