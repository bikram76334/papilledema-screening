import pandas as pd

base = r"D:\Papiledema\3.RFMiD2_0"
splits = [
    ("Training", "Training_set", "RFMiD_2_Training_labels.csv"),
    ("Validation", "Validation_set", "RFMiD_2_Validation_labels.csv"),
    ("Test", "Test_set", "RFMiD_2_Testing_labels.csv"),
]

for name, folder, file in splits:
    path = f"{base}\\{folder}\\{file}"
    df = pd.read_csv(path, encoding='latin-1')
    wnl = (df['WNL'] == 1).sum()
    ode = (df['ODE'] == 1).sum()
    iih = (df['IIH'] == 1).sum()
    print(f"{name}: WNL={wnl}, ODE={ode}, IIH={iih}")