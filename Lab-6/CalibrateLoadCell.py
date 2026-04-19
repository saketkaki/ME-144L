import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression 

# Raw Data - To be filled in
Mass    = np.array([0, 10, 20, 50, 100, 200, 500]) # [g]   (g   = gram)
LC_data = np.array([10250, 39500, 71300, 161600, 309300, 617500, 1524800]) # [int] (int = integer)

# Reshape Data (no adjustment required here)
LC_data = LC_data.reshape(-1, 1)
Mass = Mass.reshape(-1, 1)

# Fit intercept value
FIT = True

# Linear Regression - fill in parentheses with correct data arrays
LCmodel     = LinearRegression(fit_intercept = FIT).fit(LC_data, Mass)
R2          = LCmodel.score(LC_data, Mass)
Slope, Intc = float(LCmodel.coef_), float(LCmodel.intercept_)

unknown = 105000 # place holder for unknown avg int
mass_unknown = Slope * unknown + Intc # Fill in a formula to get unknown mass here

print("Unknown Mass: ", mass_unknown)
print("Slope [grams/Int]: ", Slope)
print("Int [Int]: ", Intc)
print("R^2: ", R2)

# Figures - fill in x, y data for both plots and all information fields
plt.figure()
plt.plot(LC_data, Mass , 'o')
plt.plot(LC_data, LCmodel.predict(LC_data))
plt.grid()
plt.ylabel('Mass [g]')
plt.xlabel('Load Cell Reading [int]')
plt.legend(["Raw Data","Regression"])
plt.title('Load Cell Calibration Regression')
plt.show()