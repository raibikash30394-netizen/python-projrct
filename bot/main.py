from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from openpyxl import load_workbook
import keyboard
import requests
import base64
import os
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))

BASE = 'https://rise.eye2serve.com:8443'
LOGIN_URL = BASE + '/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?saml2=disabled&sap-client=300&sap-language=EN#Shell-home'
EBIDDING_URL = BASE + '/sap/bc/ui5_ui5/sap/zvc_vendor_app/index.html?sap-client=300&sap-language=EN#/ebidding'
LOGIN_TIMEOUT = 90
PAGE_TIMEOUT = 60


def read_config():
	config = open('config.txt', 'r', encoding='utf-8-sig').readlines()
	config = [x.strip().split('>')[-1] for x in config if x.strip() != '']
	username, password, limit = config
	return username, password, int(limit)


def get_elm(driver, xpath, delay):
	return WebDriverWait(driver, delay).until(EC.presence_of_element_located((By.XPATH, xpath)))


def js_click(driver, elm):
	try:
		elm.click()
	except Exception:
		driver.execute_script("arguments[0].click();", elm)


def login_done(driver):
	if driver.find_elements(By.XPATH, "//input[@id='USERNAME_FIELD-inner']"):
		return False
	shell = driver.find_elements(By.XPATH, "//*[@id='shell-header' or @id='shell-header-hdr-begin' or contains(@class,'sapUshellShellHead') or contains(@class,'sapUshellShellHeader')]")
	return len(shell) > 0


def get_driver():
	username, password, _ = read_config()

	options = webdriver.ChromeOptions()
	options.add_experimental_option('excludeSwitches', ['enable-logging'])
	options.add_experimental_option('detach', True)
	options.add_experimental_option('prefs', {'profile.default_content_setting_values.notifications': 2})
	options.page_load_strategy = 'eager'

	print('>>> Opening Chrome')
	driver = webdriver.Chrome(options=options)
	driver.maximize_window()
	driver.get(LOGIN_URL)

	elm = get_elm(driver, "//input[@id='USERNAME_FIELD-inner']", 30)
	elm.clear()
	elm.send_keys(username)

	elm = get_elm(driver, "//input[@id='PASSWORD_FIELD-inner']", 15)
	elm.clear()
	elm.send_keys(password)

	elm = get_elm(driver, "//button[@type='submit']", 15)
	js_click(driver, elm)

	print('>>> Awaiting for login to complete')
	try:
		WebDriverWait(driver, LOGIN_TIMEOUT, poll_frequency=1).until(login_done)
	except Exception:
		raise Exception('Login failed or took too long. Check username/password in config.txt')

	print('>>> Login successful')
	return driver


def open_ebidding(driver):
	driver.get(EBIDDING_URL)
	WebDriverWait(driver, PAGE_TIMEOUT).until(lambda d: d.execute_script('return document.readyState') in ('interactive', 'complete'))
	time.sleep(2)
	if driver.find_elements(By.XPATH, "//input[@id='USERNAME_FIELD-inner']"):
		raise Exception('Session expired, login page shown')
	get_elm(driver, "//table", PAGE_TIMEOUT)
	print('>>> Ebidding page loaded')


def get_log(order_id):
	try:
		fl = open('log.txt', 'r', encoding='utf-8-sig')
		log = fl.readlines()
		fl.close()
	except Exception:
		log = []

	log = [x.strip() for x in log if x.strip() != '']
	if order_id not in log:
		return True
	print(f'>>> {order_id} is already processed')
	return False


def solve(f):
	with open(f, 'rb') as image_file:
		encoded_string = base64.b64encode(image_file.read()).decode('ascii')
	url = 'https://api.apitruecaptcha.org/one/gettext'
	data = {
		'userid': 'msk86380@gmail.com',
		'apikey': 'HkO4eMXy3er1UMHMbVZH',
		'data': encoded_string
	}
	response = requests.post(url=url, json=data, timeout=60)
	return response.json()['result']


def fill_price(driver, input_box, price):
	driver.execute_script("arguments[0].scrollIntoView({block:'center'});", input_box)
	try:
		ActionChains(driver).move_to_element(input_box).click().perform()
	except Exception:
		driver.execute_script("arguments[0].focus();", input_box)
	input_box.send_keys(Keys.CONTROL, 'a')
	input_box.send_keys(Keys.DELETE)
	input_box.send_keys(str(price))
	input_box.send_keys(Keys.TAB)
	time.sleep(0.3)


def click_save(driver):
	xpath = "//button[.//bdi[normalize-space(text())='Save'] or .//span[normalize-space(text())='Save']] | //*[@role='button'][.//bdi[normalize-space(text())='Save']]"
	elm = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, xpath)))
	driver.execute_script("arguments[0].scrollIntoView({block:'center'});", elm)
	js_click(driver, elm)
	print('>>> Clicked on Save')


def handle_captcha(driver):
	for q in range(2):
		print(f'>>> Captcha attempt: {q + 1}')
		try:
			try:
				img = get_elm(driver, "//img[@id='CaptchaImage']", 10).screenshot_as_png
			except Exception:
				print('>>> No captcha shown')
				break

			print('>>> Solving captcha')
			with open('captcha.png', 'wb') as file:
				file.write(img)
			result = solve('captcha.png')
			print(f'>>> Captcha result: {result}')

			elm = get_elm(driver, "//input[@placeholder='Enter Captcha']", 15)
			elm.clear()
			elm.send_keys(result)
			elm.send_keys(Keys.TAB)

			elm = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, "//button[.//bdi[normalize-space(text())='Yes']]")))
			js_click(driver, elm)
			print('>>> Saved')
			break
		except Exception:
			try:
				get_elm(driver, "//*[normalize-space(text())='OK']", 5)
				print('>>> Error pop up is there, recheck the prices')
				break
			except Exception:
				pass


def main():
	_, _, limit = read_config()

	sheet = load_workbook('input.xlsx').active
	rows = []
	for x in sheet.iter_rows(values_only=True):
		try:
			rw = [str(v).strip() for v in x if v is not None]
			rw = [v for v in rw if v != '']
			a, b, c = rw
			rows.append([a, b, c])
			print(rw)
		except Exception:
			pass

	driver = None
	while driver is None:
		try:
			driver = get_driver()
			open_ebidding(driver)
		except Exception as e:
			print(f'>>> {e} | retrying in 5 sec')
			try:
				driver.quit()
			except Exception:
				pass
			driver = None
			time.sleep(5)

	while True:
		fl = open('party_names_to_skip.txt', 'r', encoding='utf-8-sig')
		party_names_to_skip = [x.strip().lower() for x in fl.readlines() if x.strip() != '']
		fl.close()

		fl = open('destinations.txt', 'r', encoding='utf-8-sig')
		destinations = [x.strip().lower() for x in fl.readlines() if x.strip() != '']
		fl.close()

		try:
			print('>>> Apply filters on the page, then press ctrl+x')
			print(party_names_to_skip)
			while not keyboard.is_pressed('ctrl+x'):
				time.sleep(0.05)

			print('>>> Awaiting results')
			get_elm(driver, "//tr[1]//td[5]", 150)
			print('>>> Result table has loaded, checking now')

			cn = 0
			captcha_flag = 0
			for x in range(1, 100):
				if cn == limit:
					print(f'>>> Limit of {limit} orders reached')
					break
				try:
					destination = get_elm(driver, f"//tr[{x}]//td[6]", 1).text.strip()
				except Exception:
					break

				spi = get_elm(driver, f"//tr[{x}]//td[8]", 15).text.strip()
				order_id = get_elm(driver, f"//tr[{x}]//td[3]", 15).text.strip()
				party = get_elm(driver, f"//tr[{x}]//td[5]", 15).text.strip()

				process_flag = 0
				if party.lower() not in party_names_to_skip:
					if get_log(order_id):
						process_flag = 1
					elif destination.lower() in destinations:
						process_flag = 1

				if process_flag == 0:
					print(f'>>> Skipping {party}')
					continue

				print(f'>>> Checking if Destination: {destination} | SPI: {spi} is there in excel')
				for rw in rows:
					if rw[0].lower() == destination.lower() and spi[:4].lower().strip() == rw[1].lower():
						price = rw[2]
						print(f'>>> Found row with destination: {destination} and SPI: {spi} | Filling price: {price}')
						try:
							input_box = get_elm(driver, f"//tr[{x}]//td[10]//input", 15)
							fill_price(driver, input_box, price)
							print(f'>>> Price filled: {price} for order {order_id}')
							fl = open('log.txt', 'a', encoding='utf-8-sig')
							fl.write(order_id + '\n')
							fl.close()
							cn += 1
							captcha_flag = 1
						except Exception:
							print('>>> There is a timer currently, will try to fill in next cycle')
						break

			if captcha_flag == 1:
				click_save(driver)
				handle_captcha(driver)
				print('>>> All rows filled, clicked on save')
			else:
				print('>>> No price filled in this round, Save skipped')
		except Exception as e:
			print(f'>>> Error: {e} (line {e.__traceback__.tb_lineno})')
			if driver.find_elements(By.XPATH, "//input[@id='USERNAME_FIELD-inner']"):
				print('>>> Logged out, please restart the bot')


if __name__ == '__main__':
	password = str(input('>>> Please enter the password: '))
	if password == 'Shilpa@9137':
		main()
	else:
		print('>>> Wrong password')
