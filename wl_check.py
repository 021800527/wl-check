# Import required libraries
from selenium import webdriver
import time
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
import datetime

# Email configuration settings
EMAIL_SETTINGS = {
    'smtp_server': 'smtp.qq.com',
    'smtp_port': 465,
    'sender_email': 'send@qq.com',
    'sender_password': '123',
    'receiver_email': 'receive@qq.com'
}

# Store the previous value for comparison
previous_value = None


def send_email_notification(old_value, new_value):
    """
    Send email notification when the monitored value changes
    """
    try:
        # Email content
        subject = 'Value Change Notification'
        content = f"""
        Monitored value has changed!

        Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        Old Value: {old_value}
        New Value: {new_value}

        Please check the system promptly.
        """

        # Create email message object
        message = MIMEText(content, 'plain', 'utf-8')
        # Set sender and receiver information
        message['From'] = formataddr(('Value Monitoring System', EMAIL_SETTINGS['sender_email']))
        message['To'] = formataddr(('Administrator', EMAIL_SETTINGS['receiver_email']))
        # Set email subject
        message['Subject'] = subject

        # Connect to SMTP server
        server = smtplib.SMTP_SSL(EMAIL_SETTINGS['smtp_server'], EMAIL_SETTINGS['smtp_port'])
        # Login to email account
        server.login(EMAIL_SETTINGS['sender_email'], EMAIL_SETTINGS['sender_password'])
        # Send email
        server.sendmail(EMAIL_SETTINGS['sender_email'], [EMAIL_SETTINGS['receiver_email']], message.as_string())
        # Close SMTP connection
        server.quit()

        print("Email sent successfully!")

    except Exception as e:
        print(f"Email sending failed: {e}")


def get_current_value():
    """
    Retrieve the current value from the target system
    """
    driver = webdriver.Chrome()

    try:
        # Open the target URL
        driver.get("https://www38.polyu.edu.hk/eStudent/login.jsf")
        time.sleep(3)

        # Perform login operation
        username = driver.find_element("xpath",
                                       "/html/body/div[1]/div[2]/div[2]/div/div/table/tbody/tr/td[1]/div/div/form/table/tbody/tr[2]/td[4]/input[1]")
        username.send_keys("username")

        password = driver.find_element("xpath",
                                       "/html/body/div[1]/div[2]/div[2]/div/div/table/tbody/tr/td[1]/div/div/form/table/tbody/tr[3]/td[3]/input")
        password.send_keys("password")

        login_button = driver.find_element("xpath",
                                           "/html/body/div[1]/div[2]/div[2]/div/div/table/tbody/tr/td[1]/div/div/form/table/tbody/tr[4]/td[2]/div/input")
        login_button.click()
        time.sleep(5)

        # Navigate to target page
        first_element = driver.find_element("xpath",
                                            "/html/body/div[1]/div[3]/div[2]/div/div/div/div/div[2]/ul/li[3]/ul/li[3]/a")
        first_element.click()
        time.sleep(3)

        second_element = driver.find_element("xpath",
                                             "/html/body/div[1]/div[3]/div[2]/div/div/div/div/div[3]/form/div[1]/div/input")
        second_element.click()
        time.sleep(3)

        # Get target value
        target_element = driver.find_element("xpath",
                                             "/html/body/div[1]/div[3]/div[2]/div/div/div/div/div[3]/form/table/tbody/tr/td[3]/div[2]/div/table/tbody/tr[2]/td/table/tbody/tr[3]/td[6]")
        current_value = target_element.text

        return current_value

    except Exception as e:
        print(f"Error retrieving value: {e}")
        return None

    finally:
        driver.quit()


def monitor_value():
    """
    Main monitoring function that checks for value changes periodically
    """
    global previous_value

    print("Starting value monitoring...")
    print("Program will check every 30 minutes")
    print("Press Ctrl+C to stop monitoring")

    while True:
        try:
            # Get current value
            current_value = get_current_value()

            if current_value is not None:
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"{current_time} - Current value: {current_value}")

                # Check if value has changed
                if previous_value is None:
                    print("First value retrieved, set as baseline")
                    previous_value = current_value
                elif current_value != previous_value:
                    print(f"Value changed! From {previous_value} to {current_value}")
                    send_email_notification(previous_value, current_value)
                    previous_value = current_value
                else:
                    print("Value remains unchanged")
            else:
                print("Failed to retrieve value, will retry next time")

            # Wait for 30 minutes
            print("Waiting for 30 minutes...")
            time.sleep(1800)  # 1800 seconds = 30 minutes

        except KeyboardInterrupt:
            print("\nMonitoring stopped")
            break
        except Exception as e:
            print(f"Error during monitoring: {e}")
            time.sleep(300)  # Wait 5 minutes after error before retrying


if __name__ == "__main__":
    # Start monitoring
    monitor_value()