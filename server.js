import express from 'express';
import fs from 'node:fs/promises';

const app = express();

app.get('/forecast', async (req, res) => {

    try{ const content = await fs.readFile('./forecast.json', 'utf8');
  res.json(JSON.parse(content));}
    
 
catch (error) {
      if (error.code === 'ENOENT') {
    return res.status(404).json({ error: 'Forecast data not found' });
  }
  console.error('Error reading forecast.json:', error);
  res.status(500).json({ error: 'Internal Server Error' });

}
});
app.listen(3000, () => console.log('http://localhost:3000/forecast'));


 //test