import os
import uuid
from flask import Flask, request, jsonify, render_template_string
from supabase import create_client, Client
import resend

# Initialize Flask app
app = Flask(__name__)

# Configure Resend
resend.api_key = os.environ.get("RESEND_API_KEY")

# Initialize Supabase client
supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

# HTML template for the home page
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Institutional System - CSU</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        h1 { color: #2c3e50; text-align: center; }
        .container { max-width: 1200px; margin: 0 auto; }
        .card { background: white; border-radius: 8px; padding: 20px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .card h2 { color: #3498db; margin-top: 0; }
        input, select { padding: 10px; margin: 5px 0; border: 1px solid #ddd; border-radius: 4px; width: 100%; max-width: 300px; }
        button { background-color: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin-top: 10px; }
        button:hover { background-color: #2980b9; }
        .response { background-color: #e8f4fd; padding: 10px; border-radius: 4px; margin-top: 10px; font-family: monospace; white-space: pre-wrap; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; }
        .footer { text-align: center; margin-top: 40px; color: #7f8c8d; }
        .success { color: #27ae60; }
        .error { color: #e74c3c; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Central State University - Institutional System</h1>
        <p style="text-align: center;">PaaS-based Integration Platform</p>
        
        <div class="grid">
            <!-- Card 1: Student Registration -->
            <div class="card">
                <h2>📝 Student Registration</h2>
                <form id="registerForm">
                    <input type="text" id="fullName" placeholder="Full Name" required><br>
                    <input type="email" id="email" placeholder="Email" required><br>
                    <input type="text" id="studentId" placeholder="Student ID" required><br>
                    <select id="programme">
                        <option value="Computer Science">Computer Science</option>
                        <option value="Information Technology">Information Technology</option>
                        <option value="Software Engineering">Software Engineering</option>
                    </select><br>
                    <button type="submit">Register & Notify</button>
                </form>
                <div id="registerResponse" class="response"></div>
            </div>
            
            <!-- Card 2: Fee Payment Alert -->
            <div class="card">
                <h2>💰 Fee Payment Alert</h2>
                <form id="paymentForm">
                    <input type="text" id="paymentStudentId" placeholder="Student ID" required><br>
                    <input type="number" id="amount" placeholder="Amount (K)" step="0.01" required><br>
                    <button type="submit">Record Payment & Notify</button>
                </form>
                <div id="paymentResponse" class="response"></div>
            </div>
            
            <!-- Card 3: Publish Academic Results -->
            <div class="card">
                <h2>📚 Publish Academic Results</h2>
                <form id="resultsForm">
                    <input type="text" id="courseCode" placeholder="Course Code (e.g., ICT2010)" required><br>
                    <input type="text" id="semester" placeholder="Semester (e.g., 2025-2)" required><br>
                    <button type="submit">Publish & Notify Students</button>
                </form>
                <div id="resultsResponse" class="response"></div>
            </div>
            
            <!-- Card 4: View Students -->
            <div class="card">
                <h2>👥 View Registered Students</h2>
                <button id="fetchStudents">Fetch Students</button>
                <div id="studentsResponse" class="response"></div>
            </div>
        </div>
        
        <div class="footer">
            <p>Central State University Digital Transformation Initiative</p>
            <p>Powered by PaaS: Render | Supabase | Resend</p>
        </div>
    </div>
    
    <script>
        // Student Registration
        document.getElementById('registerForm').onsubmit = async (e) => {
            e.preventDefault();
            const response = await fetch('/api/students', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    full_name: document.getElementById('fullName').value,
                    email: document.getElementById('email').value,
                    student_id: document.getElementById('studentId').value,
                    programme: document.getElementById('programme').value
                })
            });
            const data = await response.json();
            document.getElementById('registerResponse').innerHTML = JSON.stringify(data, null, 2);
        };
        
        // Fee Payment
        document.getElementById('paymentForm').onsubmit = async (e) => {
            e.preventDefault();
            const response = await fetch('/api/payments', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    student_id: document.getElementById('paymentStudentId').value,
                    amount: parseFloat(document.getElementById('amount').value)
                })
            });
            const data = await response.json();
            document.getElementById('paymentResponse').innerHTML = JSON.stringify(data, null, 2);
        };
        
        // Publish Results
        document.getElementById('resultsForm').onsubmit = async (e) => {
            e.preventDefault();
            const response = await fetch('/api/publish-results', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    course_code: document.getElementById('courseCode').value,
                    semester: document.getElementById('semester').value
                })
            });
            const data = await response.json();
            document.getElementById('resultsResponse').innerHTML = JSON.stringify(data, null, 2);
        };
        
        // Fetch Students
        document.getElementById('fetchStudents').onclick = async () => {
            const response = await fetch('/api/students');
            const data = await response.json();
            document.getElementById('studentsResponse').innerHTML = JSON.stringify(data, null, 2);
        };
    </script>
</body>
</html>
"""

# Helper function to send email via Resend
def send_email(to_email, subject, body):
    """Send an email using Resend API"""
    try:
        params = {
            "from": "Institutional System <onboarding@resend.dev>",
            "to": [to_email],
            "subject": subject,
            "html": body
        }
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}

# Routes
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/health')
def health():
    return jsonify({"service": "institutional-system", "status": "healthy"})

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    try:
        response = supabase.table('students').select('*').execute()
        return jsonify(response.data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/students', methods=['POST'])
def register_student():
    """Register a new student and send confirmation email"""
    try:
        data = request.json
        # Insert student into database
        student_data = {
            "full_name": data['full_name'],
            "email": data['email'],
            "student_id": data['student_id'],
            "programme": data['programme']
        }
        response = supabase.table('students').insert(student_data).execute()
        
        if response.data:
            student = response.data[0]
            # Send confirmation email
            email_body = f"""
            <h2>Welcome to Central State University!</h2>
            <p>Dear {student['full_name']},</p>
            <p>Your registration has been confirmed. Here are your details:</p>
            <table border="1" cellpadding="5" style="border-collapse: collapse;">
                <tr><th>Student ID</th><td>{student['student_id']}</td></tr>
                <tr><th>Programme</th><td>{student['programme']}</td></tr>
                <tr><th>Email</th><td>{student['email']}</td></tr>
            </table>
            <p>You will receive further instructions via email.</p>
            <p>Best regards,<br>CSU Registrar's Office</p>
            """
            notification = send_email(student['email'], "Registration Confirmed", email_body)
            return jsonify({
                "message": "Student registered successfully",
                "student": student,
                "notification": notification
            })
        else:
            return jsonify({"error": "Failed to register student"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/payments', methods=['POST'])
def record_payment():
    """Record a fee payment and send confirmation"""
    try:
        data = request.json
        # Find student by student_id
        student_response = supabase.table('students').select('*').eq('student_id', data['student_id']).execute()
        
        if not student_response.data:
            return jsonify({"error": "Student not found"}), 404
        
        student = student_response.data[0]
        
        # Record payment
        payment_data = {
            "student_id": student['id'],
            "amount": data['amount'],
            "status": "paid"
        }
        payment_response = supabase.table('fee_payments').insert(payment_data).execute()
        
        # Send notification email
        email_body = f"""
        <h2>Fee Payment Confirmation</h2>
        <p>Dear {student['full_name']},</p>
        <p>We confirm receipt of your payment:</p>
        <table border="1" cellpadding="5" style="border-collapse: collapse;">
            <tr><th>Student ID</th><td>{student['student_id']}</td></tr>
            <tr><th>Amount</th><td>K{data['amount']}</td></tr>
            <tr><th>Status</th><td>Paid</td></tr>
        </table>
        <p>Thank you for your payment.</p>
        <p>Best regards,<br>CSU Bursar's Office</p>
        """
        notification = send_email(student['email'], "Fee Payment Confirmation", email_body)
        
        return jsonify({
            "message": "Payment recorded successfully",
            "payment": payment_response.data[0] if payment_response.data else payment_data,
            "notification": notification
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/publish-results', methods=['POST'])
def publish_results():
    """Publish academic results and notify students"""
    try:
        data = request.json
        course_code = data['course_code']
        semester = data['semester']
        
        # Update results to published
        update_response = supabase.table('academic_results')\
            .update({"published": True})\
            .eq('course_code', course_code)\
            .eq('semester', semester)\
            .execute()
        
        # Get affected students
        results_response = supabase.table('academic_results')\
            .select('*, students(*)')\
            .eq('course_code', course_code)\
            .eq('semester', semester)\
            .execute()
        
        notifications = []
        for result in results_response.data:
            if result['students']:
                student = result['students']
                email_body = f"""
                <h2>Academic Results Published</h2>
                <p>Dear {student['full_name']},</p>
                <p>Your results for <strong>{course_code}</strong> have been published.</p>
                <table border="1" cellpadding="5" style="border-collapse: collapse;">
                    <tr><th>Course</th><td>{result['course_name']}</td></tr>
                    <tr><th>Grade</th><td>{result['grade']}</td></tr>
                    <tr><th>Semester</th><td>{semester}</td></tr>
                </table>
                <p>Please log in to the student portal for more details.</p>
                <p>Best regards,<br>CSU Academic Office</p>
                """
                notification = send_email(student['email'], f"Results Published: {course_code}", email_body)
                notifications.append({
                    "student_id": student['student_id'],
                    "student_name": student['full_name'],
                    "status": "sent" if notification['success'] else "failed"
                })
        
        return jsonify({
            "message": f"Results published for {course_code}",
            "results_updated": len(update_response.data) if update_response.data else 0,
            "notifications_sent": len(notifications),
            "notifications": notifications
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/students/<student_id>', methods=['GET'])
def get_student_by_id(student_id):
    """Get a specific student by their student ID"""
    try:
        response = supabase.table('students').select('*').eq('student_id', student_id).execute()
        if response.data:
            return jsonify(response.data[0])
        else:
            return jsonify({"error": "Student not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)