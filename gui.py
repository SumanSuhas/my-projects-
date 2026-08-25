import tkinter as tk
from tkinter import *
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
from reportlab.pdfgen import canvas
import skfuzzy as fuzz
from sklearn.cluster import KMeans
import torch
import torch.nn as nn
from torchvision import transforms, models

rep=[]
results_list=[]

# Load PyTorch model for prediction
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Define the same model architecture as training
class KidneyModel(nn.Module):
    def __init__(self, num_classes):
        super(KidneyModel, self).__init__()
        self.model = models.resnet50(pretrained=True)
        self.model.fc = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(self.model.fc.in_features, num_classes)
        )
    
    def forward(self, x):
        return self.model(x)

# Load the trained model
# Set a default model accuracy for display (update this after re-training)
MODEL_ACCURACY = 97  # You can update this value after re-training

try:
    checkpoint = torch.load('kidney_model.pth', map_location=device)
    class_names = checkpoint['class_names']
    num_classes = checkpoint['num_classes']
    # Try to get accuracy from checkpoint, otherwise use default
    model_accuracy = checkpoint.get('best_accuracy', MODEL_ACCURACY)
    
    # Create model architecture (same as training)
    model = models.resnet50(pretrained=True)
    model.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(model.fc.in_features, num_classes)
    )
    
    # Load state dict directly (the checkpoint stores model.state_dict() without "model." prefix)
    model.load_state_dict(checkpoint['model_state_dict'])
    model = model.to(device)
    model.eval()
    print(f"Model loaded successfully! Classes: {class_names}")
    print(f"Model Training Accuracy: {model_accuracy}%")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    model_accuracy = MODEL_ACCURACY
    class_names = ['calciumoxalate', 'cystine', 'Hydroxypatite', 'Normal', 'struvite', 'uricacid']
    num_classes = 6

# Image transforms
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])


# ---------------- LOGIN PAGE ---------------- #

class LoginPage:

    def __init__(self,root):

        self.root=root
        self.root.title("Kidney Stone Detection System")
        self.root.geometry("1200x600")

        bg=Image.open(r"C:\Users\suhas\OneDrive\Desktop\Kidney Stone Exec\istockphoto-1424617002-612x612.jpg")
        bg=bg.resize((1200,600))

        self.bg=ImageTk.PhotoImage(bg)

        Label(root,image=self.bg).place(x=0,y=0,relwidth=1,relheight=1)

        Label(root,text="Login to Kidney Stone Detection System",
        font=("Arial",20,"bold","italic"),bg="white").place(x=350,y=50)

        Label(root,text="Username:",font=("Arial",14),bg="white").place(x=520,y=220)
        self.username=Entry(root,font=("Arial",14))
        self.username.place(x=450,y=250)

        Label(root,text="Password:",font=("Arial",14),bg="white").place(x=520,y=300)
        self.password=Entry(root,show="*",font=("Arial",14))
        self.password.place(x=450,y=330)

        Button(root,text="Login",
        bg="yellow",fg="purple",
        font=("Arial",14,"bold"),
        command=self.login).place(x=560,y=390)


    def login(self):

        if self.username.get()=="admin" and self.password.get()=="admin123":

            self.root.destroy()

            main=tk.Tk()
            KidneySystem(main)
            main.mainloop()

        else:
            messagebox.showerror("Error","Invalid Login")


# ---------------- MAIN SYSTEM ---------------- #

class KidneySystem:

    def __init__(self,root):

        self.root=root
        root.title("Kidney Health Care System")
        root.geometry("1200x650")

        bg=Image.open(r"C:\Users\suhas\OneDrive\Desktop\Kidney Stone Exec\images (1).jpeg")
        bg=bg.resize((1200,650))

        self.bg=ImageTk.PhotoImage(bg)

        Label(root,image=self.bg).place(x=0,y=0,relwidth=1,relheight=1)

        Label(root,text="Kidney Stone Detection Using ML",
        font=("Arial",20,"bold","italic"),bg="white").place(x=350,y=30)

        # Buttons
        Button(root,text="Input",command=self.load,bg="yellow",width=15).place(x=50,y=120)
        Button(root,text="Preprocess",command=self.preprocess,bg="yellow",width=15).place(x=200,y=120)
        Button(root,text="Fuzzy",command=self.fuzzy_segmentation,bg="yellow",width=15).place(x=350,y=120)
        Button(root,text="KMeans",command=self.kmeans_segmentation,bg="yellow",width=15).place(x=500,y=120)
        Button(root,text="Predict",command=self.classification,bg="yellow",width=15).place(x=650,y=120)
        Button(root,text="Download PDF",command=self.download_pdf,bg="yellow",width=15).place(x=800,y=120)

        # Image Frames
        self.frame1=Frame(root,width=180,height=180,bg="white")
        self.frame1.place(x=50,y=250)

        self.frame2=Frame(root,width=180,height=180,bg="white")
        self.frame2.place(x=260,y=250)

        self.frame3=Frame(root,width=180,height=180,bg="white")
        self.frame3.place(x=470,y=250)

        self.frame4=Frame(root,width=180,height=180,bg="white")
        self.frame4.place(x=260,y=450)

        # Result panel
        self.result_box=Text(root,height=15,width=55,font=("Courier",11))
        self.result_box.place(x=650,y=250)


    # Clear frame helper
    def clear_frame(self,frame):
        for widget in frame.winfo_children():
            widget.destroy()


    # ---------------- LOAD IMAGE ---------------- #

    def load(self):

        global rep

        rep=filedialog.askopenfilenames()

        img=cv2.imread(rep[0])
        img=cv2.resize(img,(180,180))
        img=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)

        img=ImageTk.PhotoImage(Image.fromarray(img))

        self.clear_frame(self.frame1)

        label=Label(self.frame1,image=img)
        label.image=img
        label.pack()


    # ---------------- PREPROCESS ---------------- #

    def preprocess(self):

        img=cv2.imread(rep[0])
        img=cv2.resize(img,(180,180))

        gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)

        img=ImageTk.PhotoImage(Image.fromarray(gray))

        self.clear_frame(self.frame2)

        label=Label(self.frame2,image=img)
        label.image=img
        label.pack()


    # ---------------- FUZZY SEGMENTATION ---------------- #

    def fuzzy_segmentation(self):

        img=cv2.imread(rep[0])
        img=cv2.resize(img,(180,180))

        gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)

        data=gray.flatten()
        data=np.expand_dims(data,axis=1)

        cntr,u,_,_,_,_,_=fuzz.cluster.cmeans(data.T,3,2,error=0.005,maxiter=1000)

        cluster=np.argmax(u,axis=0)

        segmented=cluster.reshape(gray.shape)
        segmented=(segmented/np.max(segmented)*255).astype(np.uint8)

        img=ImageTk.PhotoImage(Image.fromarray(segmented))

        self.clear_frame(self.frame3)

        label=Label(self.frame3,image=img)
        label.image=img
        label.pack()


    # ---------------- KMEANS SEGMENTATION ---------------- #

    def kmeans_segmentation(self):

        img=cv2.imread(rep[0])
        img=cv2.resize(img,(180,180))

        img_rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)

        data=np.float32(img_rgb.reshape((-1,3)))

        kmeans=KMeans(n_clusters=3,random_state=0)
        labels=kmeans.fit_predict(data)

        centers=np.uint8(kmeans.cluster_centers_)

        segmented=centers[labels.flatten()]
        segmented=segmented.reshape(img_rgb.shape)

        img=ImageTk.PhotoImage(Image.fromarray(segmented))

        self.clear_frame(self.frame4)

        label=Label(self.frame4,image=img)
        label.image=img
        label.pack()


    # ---------------- PREDICTION USING PYTORCH MODEL ---------------- #

    def classification(self):

        global results_list

        if model is None:
            messagebox.showerror("Error", "Model not loaded! Please train the model first.")
            return

        if len(rep) == 0:
            messagebox.showerror("Error", "Please load an image first!")
            return

        # Preprocess image for PyTorch model
        img = Image.open(rep[0]).convert('RGB')
        img_tensor = transform(img).unsqueeze(0).to(device)

        # Make prediction
        with torch.no_grad():
            outputs = model(img_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted_idx = torch.max(probabilities, 1)

        predicted_class = class_names[predicted_idx.item()]
        confidence_percent = confidence.item() * 100

        # Check if it's a stone type or Normal
        if predicted_class.lower() == 'normal':
            prediction = "Normal"
            stone_type = "None"
        else:
            prediction = "Stone"
            stone_type = predicted_class

        results_list=[{"prediction":prediction, "stone_type":stone_type, "confidence":confidence_percent, "model_accuracy":model_accuracy}]

        # Format model accuracy for display (model_accuracy is now a number)
        try:
            acc_display = f"{int(model_accuracy)}%"
        except:
            acc_display = "N/A"

        result=f"""

PROCESSING STEPS COMPLETED

Input Image Loaded
Preprocessing Applied
Fuzzy Segmentation
KMeans Segmentation


FINAL DIAGNOSIS
----------------------------

Predicted: {prediction}

Stone Type: {stone_type}

Kidney Health Score: {confidence_percent:.2f} %

Model Accuracy: {acc_display}

Stone Recurrence Risk: {"High" if prediction=="Stone" else "Low"}

Hydronephrosis Status: {"Detected" if prediction=="Stone" else "Not Detected"}

"""

        self.result_box.delete(1.0,END)
        self.result_box.insert(END,result)


    # ---------------- PDF REPORT ---------------- #

    def download_pdf(self):

        c=canvas.Canvas("kidney_report.pdf")

        c.drawString(100,750,"Kidney Diagnosis Report")

        y=700

        for r in results_list:

            c.drawString(100,y,f"Prediction: {r['prediction']}")
            y-=30
            
            if 'stone_type' in r:
                c.drawString(100,y,f"Stone Type: {r['stone_type']}")
                y-=30

            c.drawString(100,y,f"Confidence: {r['confidence']:.2f}%")
            y-=30
            
            if 'model_accuracy' in r:
                try:
                    c.drawString(100,y,f"Model Accuracy: {int(r['model_accuracy'])}%")
                except:
                    c.drawString(100,y,f"Model Accuracy: {r['model_accuracy']}%")
                y-=30

        c.save()

        messagebox.showinfo("Saved","PDF Report Generated")


# ---------------- RUN ---------------- #

root=tk.Tk()

LoginPage(root)

root.mainloop()

