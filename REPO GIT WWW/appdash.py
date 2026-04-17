import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd

app = dash.Dash(__name__)

df = pd.read_csv("materialsdash.csv")  # Twoja baza materiałów

app.layout = html.Div([
    dcc.Dropdown(id='class-filter', 
                 options=[{'label': c, 'value': c} for c in df['class'].unique()]),
    dcc.Graph(id='properties-chart')
])

@app.callback(Output('properties-chart', 'figure'),
              Input('class-filter', 'value'))
def update_chart(selected_class):
    filtered = df[df['class'] == selected_class]
    return px.scatter(filtered, x='yield_strength', y='density', hover_name='name')

app.run(debug=True)