import streamlit as st
import pandas as pd
import numpy as np

st.title("Streamlit 超入門")

st.write("DataFrame")

df=pd.DataFrame({
    "1列目": [1,2,3,4],
    "2列目": [10,20,30,40]
})

st.dataframe(df,width=200,height=100)
