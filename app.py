import logging
import os
import secrets
import string
from flask import Flask, jsonify
from odoo_client import OdooClient
from wordpress_client import WordPressClient

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
handler = logging.FileHandler('app.log')
handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
app.logger.addHandler(handler)

# --- Configuration from Environment Variables ---
ODOO_URL = os.environ.get('ODOO_URL', 'http://localhost:8069')
ODOO_DB = os.environ.get('ODOO_DB', 'your_odoo_db')
ODOO_USERNAME = os.environ.get('ODOO_USERNAME', 'your_odoo_username')
ODOO_PASSWORD = os.environ.get('ODOO_PASSWORD', 'your_odoo_password')

WP_URL = os.environ.get('WP_URL', 'http://localhost/wordpress')
WP_USERNAME = os.environ.get('WP_USERNAME', 'your_wp_username')
WP_PASSWORD = os.environ.get('WP_PASSWORD', 'your_wp_password')

def generate_secure_password(length=12):
    """Generates a secure random password."""
    alphabet = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(alphabet) for i in range(length))

@app.route('/')
def hello_world():
    return 'Odoo-WordPress Sync is running!'

@app.route('/sync', methods=['POST'])
def sync_data():
    """
    This endpoint fetches partners from Odoo and creates them as users in WordPress.
    It checks for existing users by email to avoid duplicates.
    """
    try:
        app.logger.info("Starting synchronization process...")
        odoo = OdooClient(ODOO_URL, ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD)
        wp = WordPressClient(WP_URL, WP_USERNAME, WP_PASSWORD)

        app.logger.info("Fetching partners from Odoo...")
        partners = odoo.search_read('res.partner', domain=[], fields=['id', 'name', 'email'])
        app.logger.info(f"Found {len(partners)} partners in Odoo.")

        created_users = []
        updated_users = []
        skipped_users = []

        for partner in partners:
            email = partner.get('email')
            if not email:
                app.logger.warning(f"Skipping partner {partner.get('id')} due to missing email.")
                skipped_users.append(partner)
                continue

            try:
                # Check if user exists in WordPress
                existing_users = wp.get('users', params={'search': email})
                if existing_users:
                    app.logger.info(f"User with email {email} already exists. Skipping.")
                    updated_users.append(existing_users[0])
                    continue

                # Create user if not exists
                user_data = {
                    'username': partner['name'],
                    'email': email,
                    'password': generate_secure_password(),
                    'first_name': partner['name'],
                }
                app.logger.info(f"Creating user for partner {partner['id']} ({email}) in WordPress.")
                new_user = wp.create('users', user_data)
                created_users.append(new_user)
                app.logger.info(f"Successfully created user {new_user['id']} for partner {partner['id']}.")

            except Exception as e:
                app.logger.error(f"Error processing partner {partner['id']} ({email}): {e}")
                skipped_users.append(partner)

        app.logger.info("Synchronization process completed.")
        return jsonify({
            'status': 'success',
            'created_users': len(created_users),
            'updated_users': len(updated_users),
            'skipped_users': len(skipped_users)
        }), 200

    except Exception as e:
        app.logger.error(f"An error occurred during the synchronization process: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
