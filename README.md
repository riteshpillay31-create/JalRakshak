# JalRakshak - AI Water Risk Detector (SDG 6: Clean Water and Sanitation)

JalRakshak is a web app that predicts whether drinking water is **Safe / Caution / Unsafe** from basic test values,
explains what is wrong, suggests actions, lets people report unsafe water, and shows a community dashboard.

## Features
- AI water risk check (Random Forest) with confidence and explanation
- Community reporting of unsafe water
- Dashboard of reports by area
- Water safety assistant (FAQ chatbot)

## Run locally
```bash
pip install -r requirements.txt
python train_model.py     # generates data + trains model
python app.py             # open http://127.0.0.1:5000
```

## Project structure
```
app.py              Flask backend + API
train_model.py      Model training
data/generate_data.py  Synthetic dataset labelled with BIS IS 10500:2012 limits
templates/ static/  Web interface
```

## Note
The training data is synthetic, labelled using BIS IS 10500:2012 / WHO limits. It is a screening tool, not a replacement for lab testing.
