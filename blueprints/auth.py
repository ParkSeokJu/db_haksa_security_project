# blueprints/auth.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from sqlalchemy import text
from extensions import db
from models import Account

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
 
    input_id = request.form.get("user_id")
    input_pw = request.form.get("password")

    # SQL Injection 시연용 취약 코드
    sql = text(f"""
        SELECT account_id, login_id, password, role, student_id, professor_id, is_active
        FROM account
        WHERE login_id = '{input_id}'
        AND password = '{input_pw}'
    """)

    user = db.session.execute(sql).mappings().first()

    if not user:
        flash("아이디 또는 비밀번호가 잘못되었습니다.")
        return redirect(url_for("auth.login"))

    if not user["is_active"]:
        flash("비활성화된 계정입니다. 관리자에게 문의하세요.")
        return redirect(url_for("auth.login"))

    session["account_id"] = user["account_id"]
    session["user_id"] = user["account_id"]
    session["login_id"] = user["login_id"]
    session["role"] = user["role"]

    if user["role"] == "student":
        return redirect(url_for("student.dashboard"))
    elif user["role"] == "professor":
        return redirect(url_for("prof.dashboard"))
    elif user["role"] == "admin":
        return redirect(url_for("admin.dashboard"))
    else:
        flash("알 수 없는 권한입니다.")
        return redirect(url_for("auth.login"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("로그아웃되었습니다.")
    return redirect(url_for("auth.login"))