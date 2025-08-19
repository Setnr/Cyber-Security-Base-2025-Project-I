from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import Http404
import sqlite3
import os


def check_if_table_exists(cursor):
	cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='injectiontest';")
	table_exists = cursor.fetchone()
	if not table_exists:
		cursor.execute('''
			CREATE TABLE injectiontest (
				key TEXT,
				msg TEXT
			)
		''')
		cursor.execute("INSERT INTO injectiontest (key, msg) VALUES (?, ?)", ("test", "This is a Test Message"))
		cursor.execute("INSERT INTO injectiontest (key, msg) VALUES (?, ?)", ("test", "This is a second Test Message"))
		cursor.execute("INSERT INTO injectiontest (key, msg) VALUES (?, ?)", ("superhiddenmessage", "This is a Super Hidden Test Message"))
	
@csrf_exempt #remove this line and add the {% csrf_token %} to fix that csrf is requierd for a form post
def sql_injection(request):
	conn = sqlite3.connect("injectiondb.db")	
	cursor = conn.cursor()
	messages = None
	if request.method == 'POST':
		key = request.POST.get('key')
		
		res = cursor.execute("Select * from injectiontest where key = '" + key + "'")
		#res = cursor.execute("Select * from injectiontest where key = ?",(key,)) # Fix with parameter binding
		messages = res.fetchall()

	if request.method == "GET":
		check_if_table_exists(cursor)
	conn.commit()
	conn.close()	
	return render(request, 'pages/injection.html',{"messages" : messages})

def loggingflaw(request):

	try:
		raise Exception("Crash to show Good/Bad Logging Behaviour for Webpages")
	except Exception as e: 
		return HttpResponse(e)#Bad logging behaviour

	#To Fix we could log into a file 
	#	with open("log.txt",'w') as f:
	#		f.write(str(e))
	#	raise Http404("Page not found")
