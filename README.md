# Portfolio-optimisation
Python portfolio optimisation program that uses Modern Portfolio Theory (MPT) to calculate the optimum weight to invest in each stock using five years of historical data from yahoo finance.
I created a list of stocks that would be the stocks I would be investing in, the program is flexible and works for any stock as long as you enter the correct ticker.
I imported 5 years worth of daily returns and stored the log returns. I used log returns since they were additive over time making it easier for statistical modelling and anuallisation.
However modern portfolio theory uses simple returns at least in the formulas I used in this project which leads to minor inaccuracies in the optimal weight calculation , I took this downside because logarithmic returns still closely approximate simple returns.

I used the matrix of daily returns to calculate an annualised covariance matrix which is crucial in the calculation we will be carrying out.
I then calculated and displayed the correlation matrix as this is a much more readable version (giving values between -1 and 1 only) of the covariance matrix and gives us a good understanding of the realtionship between each asset and why are optimal weights are what they are.
I calculated the anualised mean return by finding the mean daily return over 5 years and multiplying it by 252.

I then got into the main part of my program which was using the data I had to calculate standard deviation, expected returns and most importantly Sharpe ratio.
I created a function for each using weights we hadn't found yet as an argument.
Description for each function:

Standard deviation:
Calculate the portfolio variance (V) which uses the quadratic form which accounts for individual asset variance, its weight and the covariance between assets making it accurate in representing the variance. risk of our overall portfolio.
```math
\sigma_p^2 = \mathbf{w}^{T}\Sigma\mathbf{w}
```







