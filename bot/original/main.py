from selenium import webdriver
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.proxy import Proxy, ProxyType
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.firefox.options import Options
from openpyxl import load_workbook, Workbook
from bs4 import BeautifulSoup
import keyboard
import requests
import random
import base64
import os
import time

def get_driver():

	config = open('config.txt','r',encoding='utf-8-sig').readlines()
	config = [x.strip().split('>')[-1] for x in config if x.strip()!='']
	username,password,limit = config

	path = os.path.expandvars(r'%LOCALAPPDATA%\\Google\\Chrome\\User Data')
	options = webdriver.ChromeOptions()
	options.add_experimental_option('excludeSwitches', ['enable-logging'])
	#options.add_argument(f"user-data-dir={path}")
	caps = DesiredCapabilities().CHROME
	caps["pageLoadStrategy"] = "eager"
	prefs = {"profile.default_content_setting_values.notifications" : 2}
	options.add_experimental_option("prefs",prefs)

	driver = webdriver.Chrome(executable_path='chromedriver.exe',options=options,desired_capabilities=caps)
	driver.maximize_window()
	driver.get('https://rise.eye2serve.com:8443/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?saml2=disabled&sap-client=300&sap-language=EN#Shell-home')

	elm = get_elm(driver,"//input[@id='USERNAME_FIELD-inner']",15)
	elm.send_keys(username)
	
	elm = get_elm(driver,"//input[@id='PASSWORD_FIELD-inner']",15)
	elm.send_keys(password)

	elm = get_elm(driver,"//button[@type='submit']",15)
	driver.execute_script("arguments[0].click();", elm)

	print(f'>>> Awaiting for login to complete')
	while True:
		if 'Shell-home' in driver.current_url:
			break

	print(f'>>> Login succesfull')
	return driver

def get_elm(driver,xpath,delay):

	elm = WebDriverWait(driver, delay).until(EC.presence_of_element_located((By.XPATH, xpath)))
	return elm

def get_log(order_id):

	try:
		fl = open('log.txt','r',encoding='utf-8-sig')
		log = fl.readlines()
		fl.close()
	except:
		log = []

	log = [x.strip().replace('\n','') for x in log if x.strip()!='']
	if order_id not in log:
		return True
	else:
		print(f'>>> {order_id} is already processed')
		return False

def solve(f):
	with open(f, "rb") as image_file:
		encoded_string = base64.b64encode(image_file.read()).decode('ascii')
		url = 'https://api.apitruecaptcha.org/one/gettext'

		data = { 
			'userid':'msk86380@gmail.com', 
			'apikey':'HkO4eMXy3er1UMHMbVZH',  
			'data':encoded_string
		}
		response = requests.post(url = url, json = data)
		data = response.json()
		return data['result']

def main():

	config = open('config.txt','r',encoding='utf-8-sig').readlines()
	config = [x.strip().split('>')[-1] for x in config if x.strip()!='']
	username,password,limit = config
	limit = int(limit)

	links_workbook = load_workbook('input.xlsx')
	sheet = links_workbook.active
	rows = []
	for x in sheet.iter_rows(values_only=True):
		try:
			rw = list(x)
			rw = [str(x).strip() for x in rw if x!=None]
			rw = [x for x in rw if x.strip()!='']
			amount,destination,truck = rw
			rows.append([amount,destination,truck])
			print(rw)
		except:
			pass

	driver = get_driver()
	fg = 0
	while True:

		fl = open('party_names_to_skip.txt','r',encoding='utf-8-sig')
		names = fl.readlines()
		party_names_to_skip = [x.strip().lower() for x in names if x.strip()!='']
		fl.close()

		fl = open('destinations.txt','r',encoding='utf-8-sig')
		lines = fl.readlines()
		destinations = [x.strip().lower() for x in lines if x.strip()!='']
		fl.close()

		try:
			if fg==0:

				while True:
					try:
						driver.execute_script("window.open('');")
						driver.close()
						driver.switch_to.window(driver.window_handles[-1])
						driver.get('https://rise.eye2serve.com:8443/sap/bc/ui5_ui5/sap/zvc_vendor_app/index.html#/ebidding')
						break
					except:
						print(f'>>> Error loading the website, restarting')
						try:
							driver.quit()
						except:
							pass

						try:
							driver = get_driver()
							fg = 0
						except:
							pass

				'''
				for q in range(60):
					print(q)
					try:
						elm = get_elm(driver,"//button[./span[./span[./bdi[text()='Show Search']]]]",1)
						elm.click()
					except:
						pass

					try:
						elm = get_elm(driver,'//*[@id="__button2"]',1)
						elm.click()
						break
					except:
						pass

				#elm = get_elm(driver,'//*[@id="__button2"]',15)
				#driver.execute_script("arguments[0].click();", elm)

				time.sleep(2)
				while True:
					try:
						elm = get_elm(driver,"//div[@class='sapMInputBaseIconContainer']",15)
						elm.click()
						break
					except:
						pass

				time.sleep(2)
				elm = get_elm(driver,"//li[2]",15)
				elm.click()'''
				

			#time.sleep(2)
			#elm = get_elm(driver,"//button[./span[./span[./bdi[text()='Search']]]]",15)
			#elm.click()

			#time.sleep(10)
			print(f'>>> Awaiting for ctrl+x')
			print(party_names_to_skip)
			while True:
				if keyboard.is_pressed('ctrl+x'):
					break
			if fg==0:
				fg = 1

			print(f'>>> Awaiting results')
			for q in range(60):
				try:
					elm = get_elm(driver,"//tr[1]",15)
					break
				except:
					pass

			print(f'>>> Result table has loaded, checking now')
			elm = get_elm(driver,f"//tr[1]//td[5]",150).text.strip()
			cn = 0
			captcha_flag = 0
			for x in range(1,100):
				if cn==limit:
					print(f'>>> Limit of {limit} orders reached')
					break
				try:
					destination = get_elm(driver,f"//tr[{x}]//td[6]",1).text.strip()
				except:
					break

				spi = get_elm(driver,f"//tr[{x}]//td[8]",15).text.strip()
				order_id = get_elm(driver,f"//tr[{x}]//td[3]",15).text.strip()
				party = get_elm(driver,f"//tr[{x}]//td[5]",15).text.strip()
				#print(party,destination)
				process_flag = 0
				if party.lower().strip() not in party_names_to_skip:
					if get_log(order_id):
						process_flag = 1

					elif destination.lower().strip() in destinations:
						process_flag = 1
				else:
					print(f'>>> Skipping {party}')
					
				if process_flag==1:
					print(f'>>> Checking if Destination: {destination} | SPI: {spi} is there in excel')
					flag = 0
					for rw in rows:
						if rw[0].lower().strip() == destination.lower().strip():
							if spi[:4].lower().strip() == rw[1].lower().strip():
								price = rw[2]
								print(f'>>> Found a row with destination: {destination} and SPI: {spi} | Filling the price: {price}')
								try:
									input_box = get_elm(driver,f"//tr[{x}]//td[10]//input",15)
									try:
										ActionChains(driver).move_to_element(input_box).clear().send_keys(price).perform()
									except:
										input_box.clear()
										input_box.send_keys(price)

									fl = open('log.txt','a',encoding='utf-8-sig')
									fl.write(order_id+'\n')
									fl.close()
									cn+=1
									captcha_flag = 1
								except:
										print(f'>>> There is a timer currently, will try to fill in next cycle')
						if flag==1:
							break
				else:
					print(f'>>> Skipping {party}')
			
			elm = get_elm(driver,f"//*[text()='Save']",15)
			elm.click()

			if captcha_flag==1:
				for q in range(2):
					print(f'>>> Attempt: {q}')
					try:
						try:
							elm = get_elm(driver,"//img[@id='CaptchaImage']",10).screenshot_as_png
						except:
							break

						print(f'>>> Solving captcha')
						with open('captcha.png', 'wb') as file:
							file.write(elm)
						print(f'>>> Waiting for captcha result')
						result = solve('captcha.png')
						print(result)

						elm = get_elm(driver,"//input[@placeholder='Enter Captcha']",15)
						elm.send_keys(result)

						elm = get_elm(driver,f"//span[./bdi[text()='Yes']]",15)
						elm.click()
						break
					except Exception as e:
						
						try:
							elm = get_elm(driver,"//*[text()='OK']",5)
							print(f'>>> Error pop up is there, recheck the prices')
							break
						except:
							pass

			print(f'>>> All rows filled, clicked on save')
		except Exception as e:
			print(e,e.__traceback__.tb_lineno)

password = str(input('>>> Please enter the password: '))
if password=='Shilpa@9137':
	main()