# import numpy as np
# import pandas as pd
# import matplotlib.pyplot as plt
# from sklearn.model_selection import train_test_split        

# def relu(Z):
#     return np.maximum(0, Z)

# def relu_derivative(Z):
#     return (Z > 0).astype(float)  # ✅ Returns 1.0 or 0.0

# class ScratchNeuralNetwork:
#     def __init__(self, input_size, hidden_size, output_size, learning_rate=0.01):
#         # Initialize Weights (W) and Biases (b)
#         # We use small random numbers so the neurons start with different "opinions"
#         self.W1 = np.random.randn(input_size, hidden_size) * 0.01 #what this means is that we are going to randomly generate the weights for the first layer
#         self.b1 = np.zeros((1, hidden_size)) #what this means is that we are going to set the biases for the first layer to 0
#         self.W2 = np.random.randn(hidden_size, output_size) * 0.01 #what this means is that we are going to randomly generate the weights for the second layer
#         self.b2 = np.zeros((1, output_size)) #what this means is that we are going to set the biases for the second layer to 0
#         self.W3 = np.random.randn(hidden_size, output_size) * 0.01
#         self.b3 = np.zeros((1, output_size))
#         #what this means is that we are going to randomly generate the weights for the third layer
#         #what this means is that we are going to set the biases for the third layer to 0
#         self.lr = learning_rate #what this means is that we are going to set the learning rate to 0.01

#     def forward(self, X):
#         # Z1 = (Input * Weights) + Bias
#         self.Z1 = np.dot(X, self.W1) + self.b1
#         # A1 = Apply ReLU activation
#         self.A1 = relu(self.Z1)
#         # Z2 = Result of Layer 1 * Weights of Layer 2
#         self.Z2 = np.dot(self.A1, self.W2) + self.b2
#         self.A2 = relu(self.Z2)
#         # Hop 3 (Output)
#         self.Z3 = np.dot(self.A2, self.W3) + self.b3
#         return self.Z3  # ✅ Return the output
#     def backward(self, X, y, output):
#             m = y.shape[0]
            
#             # 1. Error at Layer 3 (Output)
#             dz3 = output - y #what this means is that we are going to calculate the error at the output layer
#             dW3 = (1/m) * np.dot(self.A2.T, dz3) #what this means is that we are going to calculate the gradient of the weights at the output layer
#             db3 = (1/m) * np.sum(dz3, axis=0, keepdims=True) #what this means is that we are going to calculate the gradient of the biases at the output layer
            
#             # 2. Error at Layer 2 (Hidden 2)
#             # We take the error from Layer 3, multiply by weights, and apply ReLU derivative (what this means is that we are going to calculate the gradient of the weights at the hidden layer)
#             dA2 = np.dot(dz3, self.W3.T)
#             dz2 = dA2 * relu_derivative(self.Z2) #what this means is that we are going to calculate the gradient of the biases at the hidden layer
#             dW2 = (1/m) * np.dot(self.A1.T, dz2) #what this means is that we are going to calculate the gradient of the weights at the hidden layer
#             db2 = (1/m) * np.sum(dz2, axis=0, keepdims=True) #what this means is that we are going to calculate the gradient of the biases at the hidden layer
            
#             # 3. Error at Layer 1 (Hidden 1)
#             dA1 = np.dot(dz2, self.W2.T) #what this means is that we are going to calculate the gradient of the biases at the hidden layer
#             dz1 = dA1 * relu_derivative(self.Z1) #what this means is that we are going to calculate the gradient of the biases at the hidden layer
#             dW1 = (1/m) * np.dot(X.T, dz1) #what this means is that we are going to calculate the gradient of the weights at the hidden layer
#             db1 = (1/m) * np.sum(dz1, axis=0, keepdims=True) #what this means is that we are going to calculate the gradient of the biases a    t the hidden layer

#             # 4. Update all weights
#             self.W3 -= self.lr * dW3 #what this means is that we are going to update the weights at the output layer
#             self.b3 -= self.lr * db3 #what this means is that we are going to update the biases at the output layer
#             self.W2 -= self.lr * dW2 #what this means is that we are going to update the weights at the hidden layer
#             self.b2 -= self.lr * db2 #what this means is that we are going to update the biases at the hidden layer
#             self.W1 -= self.lr * dW1 #what this means is that we are going to update the weights at the input layer
#             self.b1 -= self.lr * db1 #what this means is that we are going to update the biases at the input layer

#     def train(self, X, y, epochs=1000):
#         for i in range(epochs): #what this means is that we are going to train the model for 1000 epochs                output = self.forward(X) #what this means is that we are going to forward pass the input through the model
#             self.backward(X, y, output) #what this means is that we are going to backward pass the error through the model
#         if i % 100 == 0: #what this means is that we are going to print the loss every 100 epochs
#             loss = np.mean(np.square(output - y)) # Mean Squared Error
#             print(f"Epoch {i}, Loss: {loss}") #what this means is that we are going to print the loss every 100 epochs


# df = pd.read_excel('comprehensive_dataset.xlsx')


# cols_to_drop = ['url', 'Nearest Major Metro', 'TOTAL CHECK','avg_commute_time','City','State','Price/SqFt Source','Data Date','Longitude','Latitude','error','Nearest Metro',	'City Type']
# df = df.drop(columns=cols_to_drop, errors='ignore')


# # Additional cleaning steps (placeholders and low-data columns)
# df.replace(-6666666.66, np.nan, inplace=True)
# if 'avg_commute_time' in df.columns:
#     df.drop(columns=['avg_commute_time'], inplace=True)
# df = df.dropna()
# # Save the result
# df.to_excel('cleaned_dataset.xlsx', index=False)
# # Look at what we have
# # print(df.head())
# # print(f"Shape: {df.shape}") 

# df_encoded = pd.get_dummies(
#     df,
#     columns=["Region", "area_classification"],
#     dtype=int,
#     drop_first=True    
# )

# #print(df_encoded.columns)
# #print(df_encoded.head())
# #here we are going to Define your Target (y) and Features (X)
# y = df_encoded['Median Home Value ($)']  # What we want to predict
# X = df_encoded.drop(columns=['Median Home Value ($)']) # The hints/inputs

# #lets Split the data
# # We keep 20% of the data hidden so we can test the model later
# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# #Scaling
# # This shrinks large numbers (like population) so the model can handle them basiclly if certain number are drastcily diffrent the other values
# #bc of tjust the way its measured (example, poulation could be 1000000, and percantage of a inudstrt is .13)
# #so we have to scale the data to make it more manageable for the modelso nothing doesntn have a outsised impact its not suppoed to so we scale it reltave 
# #to the other values
# # Split FIRST
# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# # Then scale using ONLY training data statistics
# X_min, X_max = X_train.min(), X_train.max()
# X_train_scaled = (X_train - X_min) / (X_max - X_min)
# X_test_scaled = (X_test - X_min) / (X_max - X_min)  # Use training min/max!

# y_min, y_max = y_train.min(), y_train.max()
# y_train_scaled = (y_train - y_min) / (y_max - y_min)
# y_test_scaled = (y_test - y_min) / (y_max - y_min)

# # Initialize Model
# model = ScratchNeuralNetwork(input_size=X.shape[1], hidden_size=64, output_size=1, lr=0.1)

# Training Loop
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split        

def relu(Z):
    return np.maximum(0, Z)

def relu_derivative(Z):
    return (Z > 0).astype(float)  # ✅ Fixed: Returns float


class ScratchNeuralNetwork:
    def __init__(self, input_size, hidden_size, output_size, learning_rate=0.01):
        # He initialization for better weight starting values
        self.W1 = np.random.randn(input_size, hidden_size) * np.sqrt(2.0/input_size)
        self.b1 = np.zeros((1, hidden_size))
        self.W2 = np.random.randn(hidden_size, hidden_size) * np.sqrt(2.0/hidden_size)
        self.b2 = np.zeros((1, hidden_size))
        self.W3 = np.random.randn(hidden_size, output_size) * np.sqrt(2.0/hidden_size)
        self.b3 = np.zeros((1, output_size))
        self.lr = learning_rate

    def forward(self, X):
        self.Z1 = np.dot(X, self.W1) + self.b1
        self.A1 = relu(self.Z1)
        self.Z2 = np.dot(self.A1, self.W2) + self.b2
        self.A2 = relu(self.Z2)
        self.Z3 = np.dot(self.A2, self.W3) + self.b3
        return self.Z3  # ✅ Fixed: Return Z3, not A3

    def backward(self, X, y, output):
        m = y.shape[0]
        
        # Layer 3
        dz3 = output - y
        dW3 = (1/m) * np.dot(self.A2.T, dz3)
        db3 = (1/m) * np.sum(dz3, axis=0, keepdims=True)
        
        # Layer 2
        dA2 = np.dot(dz3, self.W3.T)
        dz2 = dA2 * relu_derivative(self.Z2)
        dW2 = (1/m) * np.dot(self.A1.T, dz2)
        db2 = (1/m) * np.sum(dz2, axis=0, keepdims=True)
        
        # Layer 1
        dA1 = np.dot(dz2, self.W2.T)
        dz1 = dA1 * relu_derivative(self.Z1)
        dW1 = (1/m) * np.dot(X.T, dz1)
        db1 = (1/m) * np.sum(dz1, axis=0, keepdims=True)

        # Update all weights
        self.W3 -= self.lr * dW3
        self.b3 -= self.lr * db3
        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1

    def train(self, X, y, epochs=1000):
        for i in range(epochs):
            output = self.forward(X)
            self.backward(X, y, output)
            
            if i % 100 == 0:  # ✅ Fixed: Indented inside loop
                loss = np.mean(np.square(output - y))
                print(f"Epoch {i}, Loss: {loss:.6f}")


# Load and clean data
df = pd.read_excel('comprehensive_dataset.xlsx')

cols_to_drop = ['url', 'Nearest Major Metro', 'TOTAL CHECK','avg_commute_time',
                'City','State','Price/SqFt Source','Data Date','Longitude',
                'Latitude','error','Nearest Metro', 'City Type']
df = df.drop(columns=cols_to_drop, errors='ignore')

df.replace(-6666666.66, np.nan, inplace=True)
if 'avg_commute_time' in df.columns:
    df.drop(columns=['avg_commute_time'], inplace=True)
df = df.dropna()

# One-hot encode
df_encoded = pd.get_dummies(
    df,
    columns=["Region", "area_classification"],
    dtype=int,
    drop_first=True    
)

# Define target and features
y = df_encoded['Median Home Value ($)']
X = df_encoded.drop(columns=['Median Home Value ($)'])

# ✅ Fixed: Split FIRST, then scale
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scale using ONLY training data statistics
X_min, X_max = X_train.min(), X_train.max()
X_train_scaled = (X_train - X_min) / (X_max - X_min + 1e-8)  # Add small number to avoid division by zero
X_test_scaled = (X_test - X_min) / (X_max - X_min + 1e-8)

y_min, y_max = y_train.min(), y_train.max()
y_train_scaled = ((y_train - y_min) / (y_max - y_min)).values.reshape(-1, 1)  # ✅ Fixed: Convert to numpy and reshape
y_test_scaled = ((y_test - y_min) / (y_max - y_min)).values.reshape(-1, 1)

# Initialize model
model = ScratchNeuralNetwork(
    input_size=X_train.shape[1], 
    hidden_size=256, 
    output_size=1, 
    learning_rate=0.01  # ✅ Lower learning rate
)

# Train
print("Starting training...")
model.train(X_train_scaled.values, y_train_scaled, epochs=10001)

# Test
predictions = model.forward(X_test_scaled.values)
test_loss = np.mean(np.square(predictions - y_test_scaled))
print(f"\nTest Loss: {test_loss:.6f}")

# Unscale predictions to see actual prices
predictions_unscaled = predictions * (y_max - y_min) + y_min
y_test_unscaled = y_test.values.reshape(-1, 1)

print(f"\nSample predictions:")
for i in range(5):
    print(f"Predicted: ${predictions_unscaled[i][0]:,.2f}, Actual: ${y_test_unscaled[i][0]:,.2f}")

print("\nTraining Complete!")