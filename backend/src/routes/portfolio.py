from flask import Blueprint, request, jsonify
from src.models.portfolio import db, Project, ContactInfo, AboutMe, Skills, ContactMessage
from src.routes.auth import login_required
import json

portfolio_bp = Blueprint('portfolio', __name__)

# Public routes (for frontend display)
@portfolio_bp.route('/projects', methods=['GET'])
def get_projects():
    try:
        projects = Project.query.filter_by(is_active=True).order_by(Project.order_index).all()
        return jsonify([project.to_dict() for project in projects]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/contact-info', methods=['GET'])
def get_contact_info():
    try:
        contact_info = ContactInfo.query.first()
        if contact_info:
            return jsonify(contact_info.to_dict()), 200
        else:
            return jsonify({}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/about-me', methods=['GET'])
def get_about_me():
    try:
        about_me = AboutMe.query.first()
        if about_me:
            return jsonify(about_me.to_dict()), 200
        else:
            return jsonify({'content': ''}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/skills', methods=['GET'])
def get_skills():
    try:
        skills = Skills.query.first()
        if skills:
            return jsonify(skills.to_dict()), 200
        else:
            return jsonify({'content': ''}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/contact-message', methods=['POST'])
def submit_contact_message():
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')

        if not name or not email or not message:
            return jsonify({'error': 'Name, email, and message are required'}), 400

        contact_message = ContactMessage(
            name=name,
            email=email,
            message=message
        )

        db.session.add(contact_message)
        db.session.commit()

        return jsonify({'message': 'Message sent successfully'}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Admin routes (require authentication)
@portfolio_bp.route('/admin/projects', methods=['GET'])
@login_required
def admin_get_projects():
    try:
        projects = Project.query.order_by(Project.order_index).all()
        return jsonify([project.to_dict() for project in projects]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/projects', methods=['POST'])
@login_required
def admin_create_project():
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description')
        technologies = data.get('technologies')
        live_demo_url = data.get('live_demo_url')
        repository_url = data.get('repository_url')
        impact = data.get('impact')
        order_index = data.get('order_index', 0)

        if not name or not description or not technologies:
            return jsonify({'error': 'Name, description, and technologies are required'}), 400

        # Convert technologies list to JSON string if it's a list
        if isinstance(technologies, list):
            technologies = json.dumps(technologies)

        project = Project(
            name=name,
            description=description,
            technologies=technologies,
            live_demo_url=live_demo_url,
            repository_url=repository_url,
            impact=impact,
            order_index=order_index
        )

        db.session.add(project)
        db.session.commit()

        return jsonify({
            'message': 'Project created successfully',
            'project': project.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/projects/<int:project_id>', methods=['PUT'])
@login_required
def admin_update_project(project_id):
    try:
        project = Project.query.get_or_404(project_id)
        data = request.get_json()

        project.name = data.get('name', project.name)
        project.description = data.get('description', project.description)
        
        technologies = data.get('technologies', project.technologies)
        if isinstance(technologies, list):
            technologies = json.dumps(technologies)
        project.technologies = technologies
        
        project.live_demo_url = data.get('live_demo_url', project.live_demo_url)
        project.repository_url = data.get('repository_url', project.repository_url)
        project.impact = data.get('impact', project.impact)
        project.order_index = data.get('order_index', project.order_index)
        project.is_active = data.get('is_active', project.is_active)

        db.session.commit()

        return jsonify({
            'message': 'Project updated successfully',
            'project': project.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/projects/<int:project_id>', methods=['DELETE'])
@login_required
def admin_delete_project(project_id):
    try:
        project = Project.query.get_or_404(project_id)
        db.session.delete(project)
        db.session.commit()

        return jsonify({'message': 'Project deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/contact-info', methods=['PUT'])
@login_required
def admin_update_contact_info():
    try:
        data = request.get_json()
        contact_info = ContactInfo.query.first()

        if not contact_info:
            contact_info = ContactInfo()
            db.session.add(contact_info)

        contact_info.email = data.get('email', contact_info.email)
        contact_info.telegram_url = data.get('telegram_url', contact_info.telegram_url)
        contact_info.linkedin_url = data.get('linkedin_url', contact_info.linkedin_url)
        contact_info.instagram_url = data.get('instagram_url', contact_info.instagram_url)
        contact_info.twitter_url = data.get('twitter_url', contact_info.twitter_url)

        db.session.commit()

        return jsonify({
            'message': 'Contact info updated successfully',
            'contact_info': contact_info.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/about-me', methods=['PUT'])
@login_required
def admin_update_about_me():
    try:
        data = request.get_json()
        content = data.get('content')

        if not content:
            return jsonify({'error': 'Content is required'}), 400

        about_me = AboutMe.query.first()

        if not about_me:
            about_me = AboutMe(content=content)
            db.session.add(about_me)
        else:
            about_me.content = content

        db.session.commit()

        return jsonify({
            'message': 'About Me updated successfully',
            'about_me': about_me.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/skills', methods=['PUT'])
@login_required
def admin_update_skills():
    try:
        data = request.get_json()
        content = data.get('content')

        if not content:
            return jsonify({'error': 'Content is required'}), 400

        # Convert skills list to JSON string if it's a list
        if isinstance(content, list):
            content = json.dumps(content)

        skills = Skills.query.first()

        if not skills:
            skills = Skills(content=content)
            db.session.add(skills)
        else:
            skills.content = content

        db.session.commit()

        return jsonify({
            'message': 'Skills updated successfully',
            'skills': skills.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/contact-messages', methods=['GET'])
@login_required
def admin_get_contact_messages():
    try:
        messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
        return jsonify([message.to_dict() for message in messages]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/admin/contact-messages/<int:message_id>/mark-read', methods=['PUT'])
@login_required
def admin_mark_message_read(message_id):
    try:
        message = ContactMessage.query.get_or_404(message_id)
        message.is_read = True
        db.session.commit()

        return jsonify({
            'message': 'Message marked as read',
            'contact_message': message.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

