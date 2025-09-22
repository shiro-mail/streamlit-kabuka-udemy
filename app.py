import pandas as pd
import yfinance as yf
import altair as alt
import streamlit as st
import numpy as np
import json
import os

st.set_page_config(page_title="株価アプリ", page_icon="📁", layout="wide")

# st.title("株価アプリ")

# st.sidebar.write("""
# # 銘柄設定
# 各銘柄の取得価格と株数を設定できます。
# """)

# 銘柄の定義
tickers={
    'TOYOTA':'7203.T',
    'NTT':'9432.T',
    'KANDEN':'9503.T',
    'EXA-W':'4259.T'
}

# 設定ファイルのパス
config_file = 'stock_config.json'

# 設定を読み込む関数
def load_config():
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {
        'purchase_prices': {
            'TOYOTA': 2500,
            'NTT': 3000,
            'KANDEN': 2800,
            'EXA-W': 1500
        },
        'share_counts': {
            'TOYOTA': 100,
            'NTT': 50,
            'KANDEN': 200,
            'EXA-W': 300
        }
    }

# 設定を保存する関数
def save_config():
    config = {
        'purchase_prices': st.session_state.purchase_prices,
        'share_counts': st.session_state.share_counts
    }
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

# 初期設定を読み込み
if 'purchase_prices' not in st.session_state or 'share_counts' not in st.session_state:
    config = load_config()
    st.session_state.purchase_prices = config['purchase_prices']
    st.session_state.share_counts = config['share_counts']

# 各銘柄の設定入力
for company in tickers.keys():
    st.sidebar.write(f"**{company}**")
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        new_purchase_price = st.number_input(
            "取得価格", 
            min_value=0, 
            value=st.session_state.purchase_prices[company],
            key=f"purchase_{company}"
        )
        if new_purchase_price != st.session_state.purchase_prices[company]:
            st.session_state.purchase_prices[company] = new_purchase_price
            save_config()
    
    with col2:
        new_share_count = st.number_input(
            "株数", 
            min_value=0, 
            value=st.session_state.share_counts[company],
            key=f"shares_{company}"
        )
        if new_share_count != st.session_state.share_counts[company]:
            st.session_state.share_counts[company] = new_share_count
            save_config()

# 銘柄選択を先頭に移動
companies = st.multiselect("銘柄を選択してください。", tickers.keys(), default=['TOYOTA'])

# 初期値を設定
days = 30

# st.write(f"過去 {days} 日間の株価")

@st.cache_data
def get_hist(days,tickers):
    df=pd.DataFrame()
    for company in tickers.keys():
        tkr=yf.Ticker(tickers[company])
        hist=tkr.history(period=f'{days}d')
        # hist.index=hist.index.strftime('%d %B %Y')
        hist.index=hist.index.strftime('%Y-%m-%d')
        hist=hist[['Close']]
        hist.columns=[company]
        hist=hist.T
        hist.index.name='Name'
        df=pd.concat([df,hist])

    # 整数にする
    df = np.floor(df).astype(int)

    return df


@st.cache_data
def get_volume_hist(days, tickers):
    df = pd.DataFrame()
    for company in tickers.keys():
        tkr = yf.Ticker(tickers[company])
        hist = tkr.history(period=f'{days}d')
        hist.index = hist.index.strftime('%Y-%m-%d')
        hist = hist[['Volume']]
        hist.columns = [company]
        hist = hist.T
        hist.index.name = 'Name'
        df = pd.concat([df, hist])

    df = df.fillna(0).astype(int)
    return df


# st.write("#### 移動平均線")
ma_cols = st.columns(4)

with ma_cols[0]:
    show_ma5 = st.checkbox("5日移動平均", key="ma5", value=False)
    # st.markdown('<span style="color:#2ca02c; font-weight: bold;">5日移動平均</span>', unsafe_allow_html=True)

with ma_cols[1]:
    show_ma25 = st.checkbox("25日移動平均", key="ma25", value=False)
    # st.markdown('<span style="color:#1f77b4; font-weight: bold;">25日移動平均</span>', unsafe_allow_html=True)

with ma_cols[2]:
    show_ma75 = st.checkbox("75日移動平均", key="ma75", value=False)
    # st.markdown('<span style="color:#ff7f0e; font-weight: bold;">75日移動平均</span>', unsafe_allow_html=True)

with ma_cols[3]:
    show_ma200 = st.checkbox("200日移動平均", key="ma200", value=False)
    # st.markdown('<span style="color:#d62728; font-weight: bold;">200日移動平均</span>', unsafe_allow_html=True)
    

# st.write("#### 出来高")
show_volume = st.checkbox("出来高を棒グラフで表示", key="volume", value=False)

total_gain = 0

cols_1 = st.columns(4)
with cols_1[0]:
    # st.write("#### 表示日数選択")
    days_input = st.text_input("日数を入力 (1〜1000)", value="30")

with cols_1[1]:
    # テキスト入力で最低株価を指定（数値以外・範囲外は補正）
    ymin_input = st.text_input("最低株価を入力 (0〜4000)", value="100")

with cols_1[2]:
    # テキスト入力で最高株価を指定（数値以外・範囲外は補正）
    ymax_input = st.text_input("最高株価を入力 (0〜4000)", value="3500")

with cols_1[3]:
    # st.markdown(":blue-badge[ホーム]")
    pass


# 整数化
days = int(days_input)
ymin = int(ymin_input)
ymax = int(ymax_input)



# 選択された銘柄の利益合計を計算
total_profit = 0
if companies:
    df = get_hist(days,tickers)
    data = df.loc[companies]
    
    for company in companies:
        current_price = data.loc[company].iloc[-1]  # 最新の価格を取得
        purchase_price = st.session_state.purchase_prices.get(company, 0)
        share_count = st.session_state.share_counts.get(company, 0)
        profit = (current_price - purchase_price) * share_count
        total_profit += profit
    
    # total_gainフィールドを表示（千円単位のコンマ付き）
    st.sidebar.text_input(f"**TOTAL GAIN**", value=f"{total_profit:,}", key="total_gain_display")
else:
    # 銘柄が選択されていない場合は0に設定
    st.text_input("TOTAL GAIN", value="0", disabled=True, key="total_gain_display")

if not companies:
    st.error("少なくとも1つの銘柄を選択してください。")
else:
    # 既に計算済みのdataを使用
    data = df.loc[companies]
    
    # 取得価格と株数の列を追加
    purchase_data = []
    share_data = []
    for company in companies:
        purchase_data.append(st.session_state.purchase_prices.get(company, 0))
        share_data.append(st.session_state.share_counts.get(company, 0))
    
    # データフレームに取得価格と株数列を追加
    data_with_purchase = data.copy()
    data_with_purchase['取得価格'] = purchase_data
    data_with_purchase['株数'] = share_data
    
    # 利益を計算（最新の価格を使用）
    profit_data = []
    for company in companies:
        current_price = data.loc[company].iloc[-1]  # 元のデータから最新の価格を取得
        purchase_price = st.session_state.purchase_prices.get(company, 0)
        share_count = st.session_state.share_counts.get(company, 0)
        profit = (current_price - purchase_price) * share_count
        profit_data.append(profit)
    
    data_with_purchase['利益'] = profit_data
    
    # 取得価格、株数、利益を一番左に移動
    cols = ['取得価格', '株数', '利益'] + [col for col in data_with_purchase.columns if col not in ['取得価格', '株数', '利益']]
    data_with_purchase = data_with_purchase[cols]
    
    # テーブルの表示幅を調整（利益列を広げる）
    st.dataframe(
        data_with_purchase,
        use_container_width=True,
        column_config={
            "取得価格": st.column_config.NumberColumn(
                "取得価格",
                help="株式の取得価格",
                format="%d"
            ),
            "株数": st.column_config.NumberColumn(
                "株数",
                help="保有株数",
                format="%d"
            ),
            "利益": st.column_config.NumberColumn(
                "利益",
                help="現在価格と取得価格の差額×株数",
                format="%d"
            )
        }
    )
    data = data.T.reset_index().rename(columns={'index': 'Date'})
    data = pd.melt(data, id_vars=['Date'], var_name='Name', value_name='Price')
    
    # 日付を時系列にし、銘柄内で移動平均を計算
    data['Date'] = pd.to_datetime(data['Date'])
    data = data.sort_values(['Name','Date'])
    if show_ma5:
        data['MA5'] = data.groupby('Name')['Price'].transform(lambda s: s.rolling(window=5, min_periods=1).mean())
    if show_ma25:
        data['MA25'] = data.groupby('Name')['Price'].transform(lambda s: s.rolling(window=25, min_periods=1).mean())
    if show_ma75:
        data['MA75'] = data.groupby('Name')['Price'].transform(lambda s: s.rolling(window=75, min_periods=1).mean())
    if show_ma200:
        data['MA200'] = data.groupby('Name')['Price'].transform(lambda s: s.rolling(window=200, min_periods=1).mean())

    # 指定範囲に値がない場合は自動スケールにフォールバック
    has_in_range = data['Price'].between(ymin, ymax).any()
    y_scale = alt.Scale(domain=[ymin, ymax]) if has_in_range else alt.Scale(nice=True)
    if not has_in_range:
        st.info("指定したY範囲内にデータがないため、自動スケールで表示します。")

    chart = (
        alt.Chart(data)
        .mark_line(opacity=0.8, strokeWidth=2)
        .encode(
            x='Date:T',
            y=alt.Y('Price:Q', stack=None, scale=y_scale),
            detail='Name:N',
            color=alt.value('#90ee90')
        )
    )

    if show_ma5:
        chart = chart + (
            alt.Chart(data)
            .mark_line(opacity=0.85, strokeDash=[1,1], strokeWidth=2)
            .encode(
                x='Date:T',
                y=alt.Y('MA5:Q', stack=None, scale=y_scale),
                detail='Name:N',
                color=alt.value('#2ca02c')
            )
        )
    if show_ma25:
        chart = chart + (
            alt.Chart(data)
            .mark_line(opacity=0.85, strokeDash=[5,3], strokeWidth=2)
            .encode(
                x='Date:T',
                y=alt.Y('MA25:Q', stack=None, scale=y_scale),
                detail='Name:N',
                color=alt.value('#1f77b4')
            )
        )
    if show_ma75:
        chart = chart + (
            alt.Chart(data)
            .mark_line(opacity=0.85, strokeDash=[2,2], strokeWidth=2)
            .encode(
                x='Date:T',
                y=alt.Y('MA75:Q', stack=None, scale=y_scale),
                detail='Name:N',
                color=alt.value('#ff7f0e')
            )
        )
    if show_ma200:
        chart = chart + (
            alt.Chart(data)
            .mark_line(opacity=0.85, strokeDash=[8,4], strokeWidth=2)
            .encode(
                x='Date:T',
                y=alt.Y('MA200:Q', stack=None, scale=y_scale),
                detail='Name:N',
                color=alt.value('#d62728')
            )
        )
    if show_volume:
        volume_df_all = get_volume_hist(days, tickers)
        volume_data = volume_df_all.loc[companies]
        volume_data = volume_data.T.reset_index().rename(columns={'index': 'Date'})
        volume_data = pd.melt(volume_data, id_vars=['Date'], var_name='Name', value_name='Volume')
        volume_data['Date'] = pd.to_datetime(volume_data['Date'])
        volume_data = volume_data.sort_values(['Name','Date'])

        volume_chart = (
            alt.Chart(volume_data)
            .mark_bar(opacity=0.3, color='#d3d3d3')
            .encode(
                x='Date:T',
                y=alt.Y('Volume:Q', axis=alt.Axis(title='出来高', orient='right')),
                detail='Name:N'
            )
        )

        chart = (chart + volume_chart).resolve_scale(y='independent')
    st.altair_chart(chart, use_container_width=True)
