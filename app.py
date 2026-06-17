from flask import Flask, request, render_template, redirect, url_for, flash, session , send_from_directory
# import sqlite3 as sql
from flask_sqlalchemy import SQLAlchemy
# from flask import Flask
from flask_mail import Mail, Message
import random
from datetime import timedelta
import os

app = Flask(__name__)

app.secret_key = "myscretkey"

#保存一天登入資訊
app.permanent_session_lifetime = timedelta(days=1)

#寄驗證信設定
app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'a121347243@gmail.com'
app.config['MAIL_PASSWORD'] = 'pkex ttmj besm xzsk'
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True

#設定連接資料庫
app.config['SQLALCHEMY_DATABASE_URI'] = (
    "mariadb+mariadbconnector://"
    "dto7amaxvy0j6fbs:"
    "lqc98silaqtcfban@"
    "thzz882efnak0xod.cbetxkdyhwsb.us-east-1.rds.amazonaws.com:"
    "3306/"
    "v5xeaz9nmbsecw0u"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

#建立表格
class User(db.Model):
    __tablename__ = "user_data"

    帳號 = db.Column(db.String(100), primary_key=True)
    密碼 = db.Column(db.String(100), nullable=False)
    姓名 = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False)

with app.app_context():
    db.create_all()
    
mail = Mail(app)

#搜尋特定資料夾的檔案  send_from_directory
@app.route("/assets/<path:filename>")
def assets(filename):
    return send_from_directory("static/assets", filename)
#驗證信寄送
def send_mail(email):
        
    code = str(random.randint(100000, 999999))
       
    msg = Message('TYY小站 帳號註冊驗證', sender = app.config['MAIL_USERNAME'], recipients = [email])
    msg.body = f"你的帳號註冊驗證碼為:{code}"
    mail.send(msg)
    return code            

#入口跳轉
@app.route("/")
def index():
    if session.get("account_login"):
        return redirect(url_for("home"))
    return redirect(url_for("login"))

#登入頁面
@app.route('/login', methods=['GET', 'POST'])
def login():
    
    if request.method == "POST":
        account = request.form.get("account")
        password = request.form.get("password")
        user = User.query.filter_by(帳號=account, 密碼=password).first()
        if user:
            session.permanent = True
            session["account_login"] = user.帳號
            session["user_name_login"] = user.姓名
            session["email_login"] = user.email
                
            return render_template('success.html',account = session["account_login"] ,
                                                  user_name = session["user_name_login"] ,
                                                  email = session["email_login"])
        else:
            error = "帳號或密碼錯誤"
            return render_template("login.html", error=error)
        
    return render_template('login.html')


#註冊頁面
@app.route("/myregister" , methods=['GET', 'POST'])

def register():
    
    account = request.form.get("account")
    password = request.form.get("password")
    user_name = request.form.get("user_name")
    email = request.form.get("email")
    
 
    if request.method == "POST":
        try:
            account = request.form.get("account")
            password = request.form.get("password")
            user_name = request.form.get("user_name")
            email = request.form.get("email")
            action = request.form.get("action")
            input_code = request.form.get("input_code")
            
            if action == "send_code":
                code = send_mail(email)
                print("驗證碼：", code)
                session["code"] = str(code)
                session["account"] = str(account)
                msg = "驗證碼已寄出"
                return  render_template("myregister.html", msg = msg , 
                                                           account=account ,
                                                           password = password ,
                                                           email = email ,
                                                           user_name = user_name)
            elif action == "register":
                code = session.get("code")
                account = session.get("account")

            if input_code == code:
                user = User.query.filter_by(帳號=account).first()
                if user != None:
                    msg = "帳號已註冊"
                    return  render_template("myregister.html", msg = msg , 
                                                               account=account ,
                                                               password = password ,
                                                               email = email ,
                                                               user_name = user_name)
                else:
                    new_user = User(
                        帳號 = account,
                        密碼 = password,
                        姓名 = user_name,
                        email = email
                    )

                    db.session.add(new_user)
                    db.session.commit()
                    
                    msg = "已完成註冊"
                        
                    session.pop("code", None)
                    session.pop("account", None)
                    
                    return render_template("register_success.html" , user_name = user_name)
            else:
                msg = "驗證碼錯誤"
                return  render_template("myregister.html", msg = msg , 
                                                           account=account ,
                                                           password = password ,
                                                           email = email ,
                                                           user_name = user_name)     
        except:
                    db.session.rollback()
                    msg = "error in insert operation"
                    return render_template("myregister.html", msg = msg ,
                                                              account=account ,
                                                              password = password ,
                                                              email = email ,
                                                              user_name = user_name)
        # finally:     
        #             return render_template("myregister.html")
        #             user_data.close()
    
    return render_template("myregister.html")

#註冊成功資訊
@app.route('/register_success', methods=['GET', 'POST'])
def register_success():
        return render_template('login.html') 
    
#會員主頁
@app.route("/home")
def home():
    return render_template("home.html")


#個人資料
@app.route("/personal_information")
def personal_information():
    account = session.get("account_login")

    if not account:
        return redirect(url_for("login"))

    user = User.query.filter_by(帳號=account).first()

    if not user:
        return redirect(url_for("login"))

    return render_template(
        "personal_information.html",
        account=user.帳號,
        user_name=user.姓名,
        email=user.email
    )

#剪刀石頭布 清除資料
@app.route("/rock_paper_scissors")
def rock_paper_scissors():
    session.pop("rps_win", None)
    session.pop("rps_tie", None)
    session.pop("rps_lose", None)

    session["rps_win"] = 0
    session["rps_tie"] = 0
    session["rps_lose"] = 0

    return render_template(
        "rock_paper_scissors.html",
        user_choice="",
        computer_choice="",
        result="",
        win=session["rps_win"],
        tie=session["rps_tie"],
        lose=session["rps_lose"]
    )

#剪刀石頭布頁面
@app.route("/rock_paper_scissors_play", methods=["POST"])
def rock_paper_scissors_play():
    user_choice = request.form.get("user_choice")

    choices = ["scissors", "stone", "paper"]
    computer_choice = random.choice(choices)

    choice_name = {
        "scissors": "剪刀",
        "stone": "石頭",
        "paper": "布"
    }

    session["rps_win"] = session.get("rps_win", 0)
    session["rps_tie"] = session.get("rps_tie", 0)
    session["rps_lose"] = session.get("rps_lose", 0)

    if user_choice == computer_choice:
        result = "平手"
        session["rps_tie"] += 1
    elif (
        user_choice == "scissors" and computer_choice == "paper"
        or user_choice == "stone" and computer_choice == "scissors"
        or user_choice == "paper" and computer_choice == "stone"
    ):
        result = "你贏了"
        session["rps_win"] += 1
    else:
        result = "你輸了"
        session["rps_lose"] += 1

    return render_template(
        "rock_paper_scissors.html",
        user_choice=choice_name.get(user_choice, ""),
        computer_choice=choice_name.get(computer_choice, ""),
        result=result,
        win=session["rps_win"],
        tie=session["rps_tie"],
        lose=session["rps_lose"]
    )


#主程式
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)