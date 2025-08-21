import csv

from robocorp.tasks import task
from robocorp import browser
from RPA.PDF import PDF
from RPA.Archive import Archive


FILE_PATH = "input/orders.csv"
HEAD_HEADER = "Head"
BODY_HEADER = "Body"
LEGS_HEADER = "Legs"
ADDRESS_HEADER = "Address"
ORDER_NUMBER_HEADER = "Order number"


@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(slowmo=100)
    go_to_robot_order_page_interaction()
    order_robots_from_csv(FILE_PATH)
    archive_receipts()


def order_robots_from_csv(file_path: str):
    for order in get_orders_data(file_path=file_path):
        close_annoying_modal_interaction()
        fill_robot_order_form_interaction(order)
        screenshot_path = get_screenshot_of_robot_interaction(filename=order[ORDER_NUMBER_HEADER])
        order_robot_interaction()
        transform_receipt_to_pdf_interaction(filename=order[ORDER_NUMBER_HEADER], screenshot_path=screenshot_path)
        go_back_to_reorder_interaction()


def order_robot_interaction():
    page = browser.page()
    page.click("#order")
    while page.is_visible('.alert-danger'):
        page = browser.page()
        page.click("#order")


def go_back_to_reorder_interaction():
    page = browser.page()
    page.click("#order-another")


def go_to_robot_order_page_interaction():
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def get_orders_data(file_path: str) -> list[dict]:
    with open(file_path) as file:
        reader = csv.DictReader(file)
        return list(reader)


def get_screenshot_of_robot_interaction(filename: str):
    page = browser.page()
    page.click("#preview")
    screenshot_path = f"output/receipts/{filename}.png"
    page.locator("#robot-preview-image").screenshot(path=screenshot_path)
    return screenshot_path

def transform_receipt_to_pdf_interaction(filename: str, screenshot_path: str):
    pdf = PDF()
    page = browser.page()
    receipt_html = page.locator("#receipt").inner_html()
    pdf_path = f"output/receipts/{filename}.pdf"
    pdf.html_to_pdf(receipt_html, pdf_path)
    pdf.add_files_to_pdf(files=[pdf_path, screenshot_path], target_document=pdf_path)


def fill_robot_order_form_interaction(order: dict):
    page = browser.page()
    page.select_option("#head", order[HEAD_HEADER])
    page.click(f"#id-body-{order[BODY_HEADER]}")
    page.fill("//form/div[3]/input", order[LEGS_HEADER])
    page.fill("#address", order[ADDRESS_HEADER])

def close_annoying_modal_interaction():
    page = browser.page()
    page.click(".btn-dark")

def archive_receipts():
    archive = Archive()
    archive.archive_folder_with_zip(
        folder="output/receipts",
        archive_name="output/receipts.zip"
    )
