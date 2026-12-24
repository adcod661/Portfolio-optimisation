import yfinance as yf
import pandas as pd
import numpy as np
from scipy.optimize import minimize
from datetime import datetime, timedelta
from fredapi import Fred
import matplotlib.pyplot as plt

#define tickers
#SPY-Most commonly used s&p fund
#BND-Most popular bond index
#GLD-Biggest commodity index
#QQQ-Biggest Nasdaq ETF
#VTI-Largest global stock index

tickers = ["ASML", "META","KO"]

end_date = datetime.today()
#set end date to today
start_date = end_date - timedelta(days=1825)
#set start date to 5 years ago
#download adjusted close prices:

adjusted_close_prices=pd.DataFrame()
#create empty data frame to store prices
for ticker in tickers:
    data = yf.download(ticker, start=start_date, end=end_date)
    # download all the stock data over 5 years for each ticker
    adjusted_close_prices[ticker] = data["Close"]


#calculate lognormal returns
log_returns = np.log(adjusted_close_prices/adjusted_close_prices.shift(1))
log_returns=log_returns.dropna()
standard_error=log_returns.sem()*252
#calculate covariance matrix:
cov_matrix=log_returns.cov()*252
corr_matrix=log_returns.corr()


mean_returns=log_returns.mean()*252
#calculate performance metric(expected return,standard deviation, sharpe ratio)
#standard deviation:
def standard_deviation(weights,cov_matrix):
    variance=weights.T @ cov_matrix @ weights
    return np.sqrt(variance)

#expected return:
def expected_returns(weights,mean_returns):
    return (weights@mean_returns)*252

#sharpe_ratio:
def sharpe_ratio(weights,mean_returns,cov_matrix,risk_free_rate):
    return (expected_returns(weights,mean_returns)-risk_free_rate)/standard_deviation(weights,cov_matrix)



#portfolio optimization:
#calculate risk free rate:
fred=Fred(api_key="b19b8e0a847924cb805a5d554eca7c4d")
tenure_treasury_rate=fred.get_series_latest_release("GS10")/100
risk_free_rate=tenure_treasury_rate.iloc[-1]

#get negative sharpe ratio to get max value:
def negative_sharpe_ratio(weights,log_returns,cov_matrix,risk_free_rate):
    return -sharpe_ratio(weights,log_returns,cov_matrix,risk_free_rate)




def optimize(mean_returns,cov_matrix,risk_free_rate):
#optimize results to get max sharpe ratio
    initial_weight=np.ones(len(tickers))/len(tickers)
    constraints = {"type": "eq", "fun": lambda weights: np.sum(weights) - 1}
    bounds = [(0, 0.5) for _ in range(len(tickers))]
    optimize_results=minimize(negative_sharpe_ratio,initial_weight,args=(mean_returns, cov_matrix, risk_free_rate),method='SLSQP',bounds=bounds,constraints=constraints)
    optimal_weights=optimize_results.x

    initial_weight= np.array([1/len(tickers)]*len(tickers))


    return optimal_weights

if __name__=="__main__":
    print(corr_matrix)
    optimal_weights=optimize(mean_returns,cov_matrix,risk_free_rate)
    stock_info=pd.DataFrame()
    for ticker in range(len(tickers)):
        stock=yf.Ticker(tickers[ticker])
        stock_info.loc[ticker,"tickers"]=tickers[ticker]
        sector=stock.info.get("sector","unknown")
        if sector=="unknown":
            sector=stock.info.get("Category","unknown")

        stock_info.loc[ticker,"sector"]=sector
        stock_info.loc[ticker,"Standard Deviation"]=log_returns[tickers[ticker]].std()*np.sqrt(252)
        stock_info.loc[ticker,"Expected return"]=log_returns[tickers[ticker]].mean()*252
    print(stock_info)
    #display analytics

    print("optimal_weights")
    for ticker,weights in zip(tickers,optimal_weights):
        print(f"{ticker},{weights:.4f}")

    optimal_portfolio_return=expected_returns(optimal_weights,mean_returns)
    optimal_portfolio_volatility=standard_deviation(optimal_weights,cov_matrix)
    optimal_sharpe_ratio=sharpe_ratio(optimal_weights,mean_returns,cov_matrix,risk_free_rate)

    print("optimal_sharpe_ratio: ",optimal_sharpe_ratio)
    print("optimal_portfolio_return: ",optimal_portfolio_return)
    print("optimal_portfolio_volatility: ",optimal_portfolio_volatility)

    plt.figure(figsize=(10,5))
    plt.bar(tickers,optimal_weights)
    plt.xlabel("Asset")
    plt.ylabel("Optimal weights")
    plt.title("Optimal weights")
    plt.show()
