import pickle
from django.shortcuts import render
from .models import Prediction

# Load model & vectorizer
model = pickle.load(open('detector/fake_model.pkl', 'rb'))
vectorizer = pickle.load(open('detector/vectorizer.pkl', 'rb'))
import re

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text

def home(request):
    result = ""
    confidence = ""

    if request.method == "POST":
        news = request.POST['news']
        news = clean_text(news)

        vec = vectorizer.transform([news])
        pred = model.predict(vec)

        # Result
        if pred[0] == 0:
            result = "Fake News ❌"
        else:
            result = "Real News ✅"
            
        score = model.decision_function(vec)
        confidence_value = abs(score[0])

        Prediction.objects.create(
            user=request.user,
            text=news,
            result=result,
            confidence=confidence_value
        )

        if request.user.is_authenticated:
            Prediction.objects.create(
                user=request.user,
                text=news,
                result=result
            )
        # Confidence (for SVM)
        try:
            score = model.decision_function(vec)
            confidence = f"Confidence Score: {abs(score[0]):.2f}"
        except:
            confidence = ""

    return render(request, 'index.html', {
        'result': result,
        'confidence': confidence
    })
    
from .models import Prediction

def dashboard(request):
    all_data = Prediction.objects.filter(user=request.user)

    fake = all_data.filter(result__contains="Fake").count()
    real = all_data.filter(result__contains="Real").count()

    data = all_data.order_by('-created_at')[:5]
    # Confidence list (example: store numeric confidence)
    confidence_scores = []
    labels = []

    for i, d in enumerate(data):
        try:
            score = float(d.confidence)  # make sure you store this
        except:
            score = 0.5

        confidence_scores.append(score)
        labels.append(f"News {i+1}")

    return render(request, 'dashboard.html', {
        'fake': fake,
        'real': real,
        'confidence_scores': confidence_scores,
        'labels': labels
    })