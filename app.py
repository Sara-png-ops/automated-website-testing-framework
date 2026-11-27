import streamlit as st
import pandas as pd, time, os
from utilities.validators import validate_url
from utilities.browser_manager import get_driver
from tests.test_page_load import run_page_load
from tests.test_page_title import run_title_test
from tests.test_links import run_link_test
from tests.test_element_validation import run_element_check
from utilities.report_generator import generate_html
from utilities.screenshot import capture_failure
st.set_page_config(page_title="Automated Website Testing Framework",layout="wide")
st.title("Automated Website Testing Framework")
url=st.text_input("Enter Website URL")
selected_tests=st.multiselect("Select Tests",["Page Load Test","Page Title Test","Link Validation","Element Validation"])
expected_title=st.text_input("Expected Title")
locator_type=st.selectbox("Locator Type",["id","name","css","xpath"])
locator=st.text_input("Locator Value")
if st.button("Run Tests"):
    if not validate_url(url): st.error('Invalid URL'); st.stop()
    driver=get_driver(); driver.get(url); results=[]; start=time.time()
    if 'Page Load Test' in selected_tests: results.append(run_page_load(driver,url))
    if 'Page Title Test' in selected_tests:
        r=run_title_test(driver,expected_title); results.append(r)
        if r['Status']=='FAIL': capture_failure(driver,'Title_Test')
    if 'Link Validation' in selected_tests: results.append(run_link_test(driver))
    if 'Element Validation' in selected_tests:
        r=run_element_check(driver,locator_type,locator); results.append(r)
        if r['Status']=='FAIL': capture_failure(driver,'Element_Test')
    duration=round(time.time()-start,2); driver.quit(); df=pd.DataFrame(results)
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Total Tests',len(results)); c2.metric('Passed',len(df[df.Status=='PASS'])); c3.metric('Failed',len(df[df.Status=='FAIL'])); c4.metric('Duration',f'{duration}s')
    st.dataframe(df)
    report=generate_html(results)
    with open(report,'rb') as f: st.download_button('Download HTML Report',f,file_name=os.path.basename(report))
