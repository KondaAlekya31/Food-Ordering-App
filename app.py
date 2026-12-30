import os
from dotenv import load_dotenv
load_dotenv()
#import Flask class from flask module
from flask import Flask, render_template,request,session,redirect,jsonify,flash
#import MySQL connector
import mysql.connector
import bcrypt
#create an object for Flask class
app=Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY")
#create a connection with MySQL database
def get_db_connection():
    mydb = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    return mydb
mydb=get_db_connection()
print("MySQL Database Connected Successfully!")
mydb.close()
#create a route
@app.route('/')
def home():
    return render_template('index.html', app_name="FoodOrderingApplication")
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        firstname=request.form['firstname']
        lastname=request.form['lastname']
        email=request.form['email']
        password=request.form['password']
        mobileno=request.form['mobileno']
        location=request.form['location']
        zipcode=request.form['zipcode']
        hashed_password=bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())
        mydb=get_db_connection()
        mycursor=mydb.cursor()
        sql="""INSERT INTO customers
        (firstname,lastname,email,password,mobileno,location,zipcode)
        VALUES (%s,%s,%s,%s,%s,%s,%s)"""
        values=(firstname,lastname,email,hashed_password.decode('utf-8'),mobileno,location,zipcode)
        mycursor.execute(sql,values)
        mydb.commit()
        mycursor.close()
        mydb.close()
        flash("Registration successful!")
        return redirect('/login')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form['email']
        password=request.form['password']
        mydb=get_db_connection()
        mycursor=mydb.cursor(dictionary=True)
        sql="SELECT * FROM customers WHERE email=%s"
        values=(email,)
        mycursor.execute(sql,values)
        customer=mycursor.fetchone()
        mycursor.close()
        mydb.close()
        if customer and bcrypt.checkpw(password.encode('utf-8'), customer['password'].encode('utf-8')):
           session['customer_id']=customer['customer_id']
           return redirect('/menu')
        else:
            return render_template('login.html',message="Invalid email or password!")
    return render_template('login.html')   
@app.route('/admin_login',methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        email=request.form['email']
        password=request.form['password']
        mydb=get_db_connection()
        mycursor=mydb.cursor(dictionary=True)
        sql="select * from admins where email=%s"
        values=(email,)
        mycursor.execute(sql,values)
        admin=mycursor.fetchone()
        mycursor.close()
        mydb.close()
        if admin and bcrypt.checkpw(password.encode('utf-8'),admin['password'].encode('utf-8')):
            session['admin_id']=admin['admin_id']
            return redirect('/admin_dashboard')
        else:
            return "Invalid Email or Password!"
    return render_template('admin_login.html') 
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect('/admin_login')
    return render_template('admin_dashboard.html')
@app.route('/admin_orders')
def admin_orders():
    if 'admin_id' not in session:
        return redirect('/admin_login')
    mydb = get_db_connection()
    mycursor = mydb.cursor(dictionary=True)
    sql = """SELECT orders.*, customers.email
             FROM orders
             JOIN customers
             ON orders.customer_id = customers.customer_id"""
    mycursor.execute(sql)
    orders = mycursor.fetchall()
    mycursor.close()
    mydb.close()
    return render_template('admin_orders.html', orders=orders) 
@app.route('/manage_food')
def manage_food():
    if 'admin_id' not in session:
        return redirect('/admin_login')
    mydb=get_db_connection()
    mycursor=mydb.cursor(dictionary=True)
    mycursor.execute("select * from food_items")
    foods=mycursor.fetchall()
    mycursor.close()
    mydb.close()
    return render_template('manage_food.html',foods=foods)
@app.route('/add_food',methods=['POST'])
def add_foods():
    if 'admin_id' not in session:
        return redirect('/admin_login')
    food_name=request.form['food_name']
    price=request.form['price']
    mydb=get_db_connection()
    mycursor=mydb.cursor()
    sql="insert into food_items(food_name,price) values(%s,%s)"
    values=(food_name,price)
    mycursor.execute(sql,values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return redirect('/manage_food')
@app.route('/update_food_price/<int:food_id>', methods=['POST'])
def update_food_price(food_id):
    if 'admin_id' not in session:
        return redirect('/admin_login')
    price=request.form['price']
    mydb=get_db_connection()
    mycursor=mydb.cursor()
    sql="update food_items set price=%s where food_id=%s"
    values = (price, food_id)
    mycursor.execute(sql, values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return redirect('/manage_food')
@app.route('/update_food_availability/<int:food_id>', methods=['POST'])
def update_food_availability(food_id):
    if 'admin_id' not in session:
        return redirect('/admin_login')
    available = request.form['available']
    mydb = get_db_connection()
    mycursor = mydb.cursor()
    sql = "UPDATE food_items SET available=%s WHERE food_id=%s"
    values = (available, food_id)
    mycursor.execute(sql, values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return redirect('/manage_food')
@app.route('/delete_food/<int:food_id>', methods=['POST'])
def delete_food(food_id):
    if 'admin_id' not in session:
        return redirect('/admin_login')
    mydb = get_db_connection()
    mycursor = mydb.cursor()
    sql = "DELETE FROM food_items WHERE food_id=%s"
    values = (food_id,)
    mycursor.execute(sql, values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return redirect('/manage_food')
@app.route('/update_order_status/<int:order_id>', methods=['POST'])
def update_order_status(order_id):
    if 'admin_id' not in session:
        return redirect('/admin_login')
    order_status = request.form['order_status']
    if order_status not in ['Pending', 'Delivered', 'Cancelled']:
        return "Invalid Order Status!"
    mydb = get_db_connection()
    mycursor = mydb.cursor()
    sql = "UPDATE orders SET order_status=%s WHERE order_id=%s"
    values = (order_status, order_id)
    mycursor.execute(sql, values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return redirect('/admin_orders')
@app.route('/admin_logout')
def admin_logout():
    session.pop('admin_id', None)
    return redirect('/admin_login')
@app.route('/menu')
def menu():
    if 'customer_id' not in session:
        return redirect('/login')
    mydb = get_db_connection()
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("select * from food_items")
    foods = cursor.fetchall()
    cursor.close()
    mydb.close()
    return render_template('menu.html', foods=foods)
@app.route('/logout')
def logout():
    session.pop('customer_id',None)
    return redirect('/login')
@app.route('/checkout')
def checkout():
    if 'customer_id' not in session:
        return redirect('/login')
    return render_template('checkout.html')
@app.route('/my_orders')
def my_orders():
    if 'customer_id' not in session:
        return redirect('/login')
    customer_id = session['customer_id']
    mydb = get_db_connection()
    mycursor = mydb.cursor(dictionary=True)
    sql = "SELECT * FROM orders WHERE customer_id=%s"
    values = (customer_id,)
    mycursor.execute(sql, values)
    orders = mycursor.fetchall()
    mycursor.close()
    mydb.close()
    return render_template('my_orders.html', orders=orders)
@app.route('/order_details/<int:order_id>')
def order_details(order_id):
    if 'customer_id' not in session:
        return redirect('/login')
    mydb=get_db_connection()
    mycursor=mydb.cursor(dictionary=True)
    sql="""select order_items. * from order_items join orders on order_items.order_id=orders.order_id
    where order_items.order_id=%s and orders.customer_id=%s"""
    values=(order_id,session['customer_id'])
    mycursor.execute(sql,values)
    items=mycursor.fetchall()
    mycursor.close()
    mydb.close()
    return render_template('order_details.html',items=items,order_id=order_id)
@app.route('/place_order',methods=['POST'])
def place_order():
    cart=request.get_json()
    total_price=0
    for item in cart:
        total_price += item['quantity'] * item['price']
    customer_id=session['customer_id']
    mydb=get_db_connection()
    mycursor=mydb.cursor()
    sql="insert into orders(customer_id,total_price) values (%s,%s)"
    values=(customer_id,total_price)
    mycursor.execute(sql,values)
    order_id=mycursor.lastrowid
    for item in cart:
        sql=""" insert into order_items (order_id,food_name,quantity,price)
        values (%s,%s,%s,%s)"""
        values=(
            order_id,item['name'],item['quantity'],item['price']
        )
        mycursor.execute(sql,values)
    mydb.commit()
    mycursor.close()
    mydb.close()
    return jsonify({
        'success':True,
        'message':'Order placed successfully!'
    })
#run the Flask Application
if __name__== '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)