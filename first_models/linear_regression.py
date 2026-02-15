import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import numpy as np
import matplotlib.pyplot as plt
#Train the Model (The "Learning" step)
#.fit works by finding the best fit line for the data and finding the best way to predict the target variable
#the best fit line is the line that minimizes the distance between the data points and the line
#the best way to predict the target variable is the line that minimizes the distance between the data points and the line
#the distance between the data points and the line is the error
#the error is the difference between the predicted value and the actual value
#the predicted value is the value that the model predicts the target variable to be
#the actual value is the value that the target variable is
#the error is the difference between the predicted value and the actual value
############# How .fit() Works (Linear Regression):
#
# 1. THE FORMULA: 
#    The model assumes life is a math equation:
#    Price = (Weight * Income) + Intercept
#    It just needs to find the "perfect" numbers for the Weight and Intercept.
#
# 2. THE "FIT" (Learning by Mistake):
#    - START: The model makes a blind guess (e.g., Weight = 0).
#    - CHECK: It compares its guess to the actual data (y_train) and sees a huge error.
#    - ADJUST: It nudges the Weight up or down to see if the error shrinks.
#    - REPEAT: It does this "Trial and Error" thousands of times (Gradient Descent).
#    - The model will continue to adjust the Weight until the error is minimized to the best possible fit line  
#    - The bias is the difference between the predicted value and the actual value
#    - The bias is the difference between the predicted value and the actual value  
#      so the bias get adjusted until the error is minimized to the best possible fit line
#      so the bias = the difference between the predicted value and the actual value
#    - gradian descent is the process of adjusting the weights and biases to minimize the error it works by
#    - gradian descent works by calculating the gradient of the error function with respect to the weights and biases and then adjusting the weights and biases in the direction of the gradient
# 3. THE GOAL: 
#    Find the "Line of Best Fit"—the specific math equation that minimizes 
#    the total distance to every real data point.

class LinearRegressionFromScratch:
    """
    Linear Regression model that predicts: y = X @ weights + bias
    Built from scratch to understand exactly what's happening!
    """
    
    def __init__(self, learning_rate=0.1, method='gradient_descent'):
        """
        Initialize the model
        
        learning_rate: How big of steps to take when updating weights
        method: 'gradient_descent' or 'closed_form'
        """
        self.lr = learning_rate  # How much to adjust weights each step
        self.method = method  # Which training method to use
        self.weights = None  # Will store the weights (one for each feature)
        self.bias = None  # Will store the bias (base price)
        self.loss_history = []  # Track how loss changes over time
    
    def fit(self, X, y, epochs=1000000):
        """
        Train the model to find the best weights and bias
        
        X: Input features (house data like sqft, bedrooms, etc.)
        y: Target values (actual house prices)
        epochs: How many times to iterate through the data
        """
        # Convert to numpy arrays if they're pandas DataFrames
        if isinstance(X, pd.DataFrame):
            X = X.values  # what this means is that we convert pandas to numpy array
        if isinstance(y, pd.Series):
            y = y.values.reshape(-1, 1)  # what this means is that we convert to column vector
        y = np.asarray(y).reshape(-1, 1)

        # Get the dimensions of our data
        n_samples, n_features = X.shape  # what this means is that we get number of houses and number of features
        
        # Choose which training method to use
        if self.method == 'closed_form':
            # Use the quick mathematical formula (instant!)
            self._fit_closed_form(X, y)
        else:
            # Use gradient descent (iterative, like neural networks)
            self._fit_gradient_descent(X, y, epochs)
    
    def _fit_closed_form(self, X, y):
        """
        Closed-form solution using the Normal Equation
        This calculates the perfect weights in ONE step!
        
        Formula: weights = (X^T X)^-1 X^T y
        """
        # Add a column of 1s to X for the bias term
        # what this means is that we're adding a feature that's always 1 so bias can be calculated
        X_with_bias = np.column_stack([np.ones(len(X)), X])
        
        # Calculate the optimal weights using the formula
        # what this means is that we use matrix math to find perfect weights instantly
        weights_with_bias = np.linalg.pinv(X_with_bias) @ y #what this means is that we use the pseudo inverse to find the best weights
        
        # Split out the bias and weights
        self.bias = float(weights_with_bias[0])  # what this means is that the first value is the bias
        self.weights = weights_with_bias[1:]  # what this means is that the rest are the feature weights
        
        # Calculate final loss for tracking
        predictions = self.predict(X)
        loss = np.mean((predictions - y) ** 2)
        self.loss_history.append(loss)
        
        print(f"Closed-form solution found!")
        print(f"Final Loss: {loss:.6f}")
    
    def _fit_gradient_descent(self, X, y, epochs):
        """
        Gradient descent: Iteratively adjust weights to minimize error
        This is the same process as your neural network!
        """
        n_samples, n_features = X.shape
        
        # Initialize weights and bias with small random values
        # what this means is that we start with random guesses for weights
        self.weights = np.random.randn(n_features, 1) * 0.01
        self.bias = 0  # what this means is that we start bias at zero
        
        # Training loop - repeat many times to improve weights
        for epoch in range(epochs):
            
            # STEP 1: FORWARD PASS - Make predictions with current weights
            # what this means is that we calculate predictions using current weights
            predictions = X @ self.weights + self.bias
            # predictions = (n_samples, 1) - one prediction per house
            
            # STEP 2: CALCULATE ERROR - How wrong are we?
            # what this means is that we find the difference between prediction and actual
            errors = predictions - y
            # errors = (n_samples, 1) - one error per house
            
            # STEP 3: CALCULATE LOSS - Overall measure of how bad we're doing
            # what this means is that we average the squared errors to get one number
            loss = np.mean(errors ** 2)
            # loss = single number (Mean Squared Error)
            
            # STEP 4: CALCULATE GRADIENTS - Which direction to adjust weights?
            # what this means is that we calculate how much each weight contributed to the error
            
            # Gradient for weights: how much did each feature contribute to error?
            dW = (1/n_samples) * (X.T @ errors)
            # what this means is that we multiply each feature by its error and average
            # X.T @ errors is the same as: for each feature, sum(feature_value × error)
            # dW = (n_features, 1) - one gradient per weight
            
            # Gradient for bias: average of all errors
            db = (1/n_samples) * np.sum(errors)
            # what this means is that we just average all the errors for the bias
            # db = single number
            
            # STEP 5: UPDATE WEIGHTS - Adjust in opposite direction of gradient
            # what this means is that we move weights in the direction that reduces error
            self.weights = self.weights - self.lr * dW
            # what this means is that we subtract a small fraction of the gradient from weights
            
            self.bias = self.bias - self.lr * db
            # what this means is that we subtract a small fraction of the gradient from bias
            
            # STEP 6: TRACK PROGRESS - Save the loss for this epoch
            self.loss_history.append(loss)
            
            # Print progress every 100 epochs
            if epoch % 100 == 0:  # what this means is that we print every 100th iteration
                print(f"Epoch {epoch}/{epochs}, Loss: {loss:.6f}")
        
        print(f"\nTraining complete!")
        print(f"Final Loss: {self.loss_history[-1]:.6f}")
    
    def predict(self, X):
        """
        Make predictions on new data
        
        X: Input features to predict on
        Returns: Predicted values
        """
        # Convert to numpy if needed
        if isinstance(X, pd.DataFrame):
            X = X.values
        
        # Make predictions using the formula: y = X @ weights + bias
        # what this means is that we multiply features by weights and add bias
        predictions = X @ self.weights + self.bias
        
        return predictions
    
    def score_scaler(self, X, y):
        """
        Calculate R² score (how well the model fits the data)
        1.0 = perfect fit, 0.0 = as good as just guessing the average
        """
        # Convert to numpy if needed
        if isinstance(y, pd.Series):
            y = y.values.reshape(-1, 1)
        
        # Make predictions
        predictions = self.predict(X)
        
        # Calculate R² score
        # what this means is that we compare our predictions to just guessing the mean
        ss_total = np.sum((y - np.mean(y)) ** 2)  # Total variance in data
        ss_residual = np.sum((y - predictions) ** 2)  # Variance we didn't explain
        r2 = 1 - (ss_residual / ss_total)  # Proportion of variance explained
        
        return r2
    #min/max   
    def score_minmax(self, X, y):
        # Get predictions
        predictions = self.predict(X)
        
        # Force everything to be 1D 'flat' arrays
        # This turns (191, 1) or (191, 761) into (191,)
        y_flat = np.array(y).flatten()
        pred_flat = np.array(predictions).flatten()
        
        # Now the math works without the 'broadcast' error
        ss_total = np.sum((y_flat - np.mean(y_flat)) ** 2)
        ss_residual = np.sum((y_flat - pred_flat) ** 2)
        r2 = 1 - (ss_residual / ss_total)
        
        return r2

    def plot_loss(self):
        """
        Plot how the loss decreased during training
        """
        plt.figure(figsize=(10, 6))
        plt.plot(self.loss_history)
        plt.xlabel('Epoch')
        plt.ylabel('Loss (MSE)')
        plt.title('Training Loss Over Time')
        plt.grid(True)
        plt.show()
    
    def get_feature_importance(self, feature_names=None):
        """
        Show which features are most important (largest weights)
        """
        if feature_names is None:
            feature_names = [f'Feature {i}' for i in range(len(self.weights))]
        
        # Create a DataFrame of features and their weights
        importance = pd.DataFrame({
            'Feature': feature_names,
            'Weight': self.weights.flatten()
        })
        
        # Sort by absolute weight (biggest impact)
        importance['Abs_Weight'] = np.abs(importance['Weight'])
        importance = importance.sort_values('Abs_Weight', ascending=False)
        
        return importance[['Feature', 'Weight']]


# ========================================
# EXAMPLE USAGE WITH YOUR HOUSE DATA
# ========================================

# Load your data
df = pd.read_excel('comprehensive_dataset.xlsx')


cols_to_drop = ['url', 'Nearest Major Metro', 'TOTAL CHECK','avg_commute_time','City','State','Price/SqFt Source','Data Date','Longitude','Latitude','error','Nearest Metro',	'City Type','population_density']
df = df.drop(columns=cols_to_drop, errors='ignore')


# Additional cleaning steps (placeholders and low-data columns)
df.replace(-6666666.66, np.nan, inplace=True)
if 'avg_commute_time' in df.columns:
    df.drop(columns=['avg_commute_time'], inplace=True)
df = df.dropna()
# Save the result
df.to_excel('cleaned_dataset.xlsx', index=False)
# Look at what we have
#    print(df.head())
#    print(f"Shape: {df.shape}") 
df_encoded = pd.get_dummies(
    df,
    columns=["Region", "area_classification"],
    dtype=int,
    drop_first=True    
)

#print(df_encoded.columns)
#print(df_encoded.head())
#here we are going to Define your Target (y) and Features (X)
y = df_encoded['Median Home Value ($)']  # What we want to predict
X = df_encoded.drop(columns=['Median Home Value ($)']) # The hints/inputs


# Encode categorical variables
# We keep 20% of the data hidden so we can test the model later
# Split the data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scale the features (important for gradient descent!)
# what this means is that we normalize features so they're all in similar ranges
range_ = X_train.max() - X_train.min()
range_[range_ == 0] = 1
X_train_scaled = (X_train - X_train.min()) / range_
X_test_scaled = (X_test - X_train.min()) / range_


# Also scale y (makes learning rate easier to tune)
y_min, y_max = y_train.min(), y_train.max()
y_train_scaled = (y_train - y_min) / (y_max - y_min)
y_test_scaled = (y_test - y_min) / (y_max - y_min)
# 1. Initialize scalers
# # We need TWO scalers: one for inputs (X) and one for targets (y)
# scaler_X = StandardScaler()
# scaler_y = StandardScaler()
# # 2. Scale Features (X)
# # FIT only on Train (learns mean/std), then TRANSFORM both
# X_train_scaled = scaler_X.fit_transform(X_train)
# X_test_scaled = scaler_X.transform(X_test)
# # 3. Scale Target (y)
# # Reshape is required because scaler expects a 2D matrix (column), not a flat list
# y_train_reshaped = y_train.values.reshape(-1, 1)
# y_test_reshaped = y_test.values.reshape(-1, 1)

# y_train_scaled = scaler_y.fit_transform(y_train_reshaped)
# y_test_scaled = scaler_y.transform(y_test_reshaped)
# IMPORTANT: When you feed y_train_scaled into your custom model later,
# you might need to flatten it back to 1D depending on your code:
# model.fit(X_train_scaled, y_train_scaled.flatten())
print("="*60)
print("METHOD 1: GRADIENT DESCENT (Like Neural Networks)")
print("="*60)

# Create and train model using gradient descent
model_gd = LinearRegressionFromScratch(
    learning_rate=0.01,  # How big our steps are
    method='gradient_descent'
)

model_gd.fit(
    X_train_scaled.values,
    y_train_scaled.values.reshape(-1, 1),
    epochs=200000
)


# Make predictions
predictions_gd = model_gd.predict(X_test_scaled.values)

# Unscale predictions back to real prices
predictions_gd_unscaled = predictions_gd * (y_max - y_min) + y_min
y_test_unscaled = y_test.values.reshape(-1, 1)

# Calculate metrics
mae_gd = np.mean(np.abs(predictions_gd_unscaled - y_test_unscaled))
r2_gd = model_gd.score_minmax(X_test_scaled.values, y_test_scaled.values)

print(f"\nTest R² Score: {r2_gd:.4f}")
print(f"Test MAE: ${mae_gd:,.2f}")

print("\nSample Predictions (Gradient Descent):")
for i in range(5):
    print(f"Predicted: ${predictions_gd_unscaled[i][0]:,.2f}, Actual: ${y_test_unscaled[i][0]:,.2f}")

# Plot the loss curve
model_gd.plot_loss()

print("\n" + "="*60)
print("METHOD 2: CLOSED-FORM SOLUTION (Instant!)")
print("="*60)

# Create and train model using closed-form solution
model_cf = LinearRegressionFromScratch(method='closed_form')
model_cf.fit(X_train_scaled.values, y_train_scaled.values)

# Make predictions
predictions_cf = model_cf.predict(X_test_scaled.values)

# Unscale predictions
predictions_cf_unscaled = predictions_cf * (y_max - y_min) + y_min

# Calculate metrics
mae_cf = np.mean(np.abs(predictions_cf_unscaled - y_test_unscaled))
r2_cf = model_cf.score_minmax(X_test_scaled.values, y_test_scaled.values)

print(f"\nTest R² Score: {r2_cf:.4f}")
print(f"Test MAE: ${mae_cf:,.2f}")

print("\nSample Predictions (Closed-Form):")
for i in range(5):
    print(
    f"Predicted: ${predictions_cf_unscaled[i][0]:,.2f}, "
    f"Actual: ${y_test_unscaled[i][0]:,.2f}"
)

print("\n" + "="*60)
print("FEATURE IMPORTANCE")
print("="*60)

# Show which features matter most
importance = model_cf.get_feature_importance(X.columns)
print("\nTop 10 Most Important Features:")
print(importance.head(10))

print("\n" + "="*60)
print("COMPARING TO YOUR NEURAL NETWORK")
print("="*60)

print(f"""
Linear Regression Results:
- Training time: Instant (closed-form) or ~1 second (gradient descent)
- Test MAE: ${mae_cf:,.2f}
- R² Score: {r2_cf:.4f}
- Interpretable: YES (can see feature weights)

Your Neural Network Results:
- Training time: ~10-30 seconds
- Test MAE: ~$50,000-100,000 (from your earlier run)
- R² Score: Unknown
- Interpretable: NO (black box)

For this house price problem, Linear Regression is likely:
✓ Faster to train
✓ Easier to interpret
✓ Possibly more accurate (if relationship is mostly linear)
""")

# Compare both methods
print("\n" + "="*60)
print("GRADIENT DESCENT vs CLOSED-FORM")
print("="*60)

print(f"""
Gradient Descent:
- MAE: ${mae_gd:,.2f}
- R² Score: {r2_gd:.4f}
- Training time: ~1 second
- Pros: Works for huge datasets, same as neural networks
- Cons: Need to tune learning rate, slower

Closed-Form:
- MAE: ${mae_cf:,.2f}
- R² Score: {r2_cf:.4f}
- Training time: Instant
- Pros: Perfect solution in one step, no tuning needed
- Cons: Slow with huge datasets, can't handle all problems
""")
# model = LinearRegression()
# model.fit(X_train_scaled, y_train)

# R-Squared (R²) Explained:
# Think of R² as a "success score" for your model from 0 to 1.
# 
# 1. THE "DUMB" BASELINE: A model that ignores all inputs (X) and 
#    just guesses the average (mean) of Y every time. 
# 2. THE "SMART" MODEL: Your actual model that tries to find 
#    patterns between X and Y.
#
# R² = (Total Error in Dumb Model - Error in Smart Model) / Total Error in Dumb Model
#
# INTUITION: 
# It's the % of the "mess" (variance) you cleaned up by being smart.
# - R² = 0.80: Your model removed 80% of the guessing error.
# - R² = 0.00: Your model is as useless as just guessing the average.
#evals
# 1. Build the new row
new_city_json = {
    'Price per Sq Ft ($)': 162.0,
    'Population': 147522,
    'Distance to Nearest Metro (miles)': 14,
    'median_income': 67333,
    'unemployment_rate': 4.1,
    'median_age': 34.1,
    'land_area_sq_mi': 49.1,
    'population_per_sq_mi': 3004.4,
    'college_ed_rate': 21.0,
    'Agriculture/Mining': 0.005,
    'Construction': 0.097,
    'Manufacturing': 0.081,
    'Wholesale Trade': 0.031,
    'Retail Trade': 0.117,
    'Transportation/Utilities': 0.069,
    'Information': 0.022,
    'Finance/Real Estate': 0.075,
    'Professional Services': 0.099,
    'Education/Health': 0.217,
    'Arts/Entertainment': 0.093,
    'Other Services': 0.060,
    'Public Administration': 0.034,
    'Region_Northeast': 0,
    'Region_South': 1,
    'Region_West': 0,
    'area_classification_suburban': 1,
    'area_classification_urban': 0
}

# 2. Align columns
new_row = pd.DataFrame([new_city_json])[X.columns]
new_row = new_row.fillna(0)

# 3. Scale using TRAIN statistics
range_ = X_train.max() - X_train.min()
range_[range_ == 0] = 1

new_row_scaled = (new_row - X_train.min()) / range_

# 4. Predict (CLOSED-FORM OR GD — choose one)
pred_scaled = model_gd.predict(new_row_scaled.values)

# 5. Unscale target
predicted_value = pred_scaled * (y_max - y_min) + y_min

print(f"Predicted Median Home Value: ${predicted_value[0][0]:,.2f}")
