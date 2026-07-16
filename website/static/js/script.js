// script.js - handles prediction form and chart rendering
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('prediction-form');
  const resultBox = document.getElementById('result');

  async function plotPrediction(times, preds){
    const trace = { x: times, y: preds, mode: 'lines+markers', name: 'Leak Probability', line:{color:'#fd7e14'} };
    const layout = { margin:{t:20,l:40,r:20,b:40}, yaxis:{title:'Probability', range:[0,1]} };
    Plotly.newPlot('leak-prediction-chart',[trace], layout, {responsive:true});
  }

  form.addEventListener('submit', async (e) =>{
    e.preventDefault();
    const payload = {
      temperature: parseFloat(document.getElementById('temp-input').value || 0),
      pressure: parseFloat(document.getElementById('press-input').value || 0),
      radiation: parseFloat(document.getElementById('rad-input').value || 0)
    };

    resultBox.textContent = 'Analyzing...';
    try{
      const resp = await fetch('/predict', {
        method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)
      });
      const data = await resp.json();
      if(data.success){
        const pct = (data.leak_probability*100).toFixed(1) + '%';
        resultBox.innerHTML = `<strong>Leak Probability:</strong> ${pct}`;
        await plotPrediction(data.times, data.predictions);
      } else {
        resultBox.textContent = 'Prediction failed';
      }
    }catch(err){
      resultBox.textContent = 'Error: '+err.message;
    }
  });

  // initial sample plot (no data yet)
  Plotly.newPlot('leak-prediction-chart',[],{margin:{t:20}});
});
