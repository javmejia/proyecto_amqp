// static/main.js

document.addEventListener("DOMContentLoaded", () => {
  fetchAndRenderDashboard();
  setInterval(fetchAndRenderDashboard, 5000);
});

let chartRefs = {};  // Para evitar duplicados

async function fetchAndRenderDashboard() {
  try {
    const res = await fetch("/data");
    const data = await res.json();

    renderAlertCards(data);       // 3. Indicador de alertas
    renderResumenTable(data);     // 2. Tabla resumen
    renderLineCharts(data);       // 1. Gráficas por sensor
    renderHistograms(data);       // 4. Histogramas
    renderSemaforos(data);        // 5. Semáforo por zona
  } catch (e) {
    console.error("Error al cargar los datos:", e);
  }
}

// Límites de cada sensor
const LIMITES = {
  temperatura: { min: 18, max: 30 },
  humedad: { min: 30, max: 70 },
  aire: { min: 0, max: 800 }
};

/* -------------------- 3. ALERTAS -------------------- */
function renderAlertCards(data) {
  const cont = { temperatura: 0, humedad: 0, aire: 0 };

  data.forEach(d => {
    const lim = LIMITES[d.tipo];
    if (lim && (d.valor < lim.min || d.valor > lim.max)) {
      cont[d.tipo]++;
    }
  });

  ["temperatura", "humedad", "aire"].forEach(sensor => {
    const el = document.querySelector(`#alert-${sensor}`);
    if (el) el.innerText = cont[sensor];
  });
}

/* -------------------- 2. TABLA RESUMEN -------------------- */
function renderResumenTable(data) {
  const sensores = ["temperatura", "humedad", "aire"];
  const zonas = ["centro", "parque", "zona_escolar"];
  const resumen = {};

  sensores.forEach(s => resumen[s] = { centro: 0, parque: 0, zona_escolar: 0, total: 0 });

  data.forEach(d => {
    if (resumen[d.tipo]) {
      resumen[d.tipo][d.zona]++;
      resumen[d.tipo].total++;
    }
  });

  const tbody = document.querySelector("#tabla-resumen tbody");
  tbody.innerHTML = "";

  sensores.forEach(sensor => {
    const r = resumen[sensor];
    tbody.innerHTML += `
      <tr>
        <td>${sensor}</td>
        <td>${r.centro}</td>
        <td>${r.parque}</td>
        <td>${r.zona_escolar}</td>
        <td>${r.total}</td>
      </tr>`;
  });
}

/* -------------------- 1. GRÁFICAS POR SENSOR -------------------- */
function renderLineCharts(data) {
  const sensores = ["temperatura", "humedad", "aire"];
  const zonas = ["centro", "parque", "zona_escolar"];

  sensores.forEach(sensor => {
    const canvas = document.getElementById(`line-${sensor}`);
    if (!canvas) return;

    const datasets = zonas.map(zona => {
      const puntos = data
        .filter(d => d.tipo === sensor && d.zona === zona)
        .map(d => ({ x: d.timestamp, y: d.valor }));
      return {
        label: zona,
        data: puntos,
        tension: 0.3,
        fill: false
      };
    });

    if (chartRefs[sensor]) chartRefs[sensor].destroy();

    chartRefs[sensor] = new Chart(canvas, {
      type: "line",
      data: { datasets },
      options: {
        responsive: true,
        plugins: {
          title: { display: true, text: `Evolución de ${sensor}` },
          annotation: {
            annotations: {
              min: {
                type: 'line',
                yMin: LIMITES[sensor].min,
                yMax: LIMITES[sensor].min,
                borderColor: 'orange',
                label: { content: 'Min', enabled: true }
              },
              max: {
                type: 'line',
                yMin: LIMITES[sensor].max,
                yMax: LIMITES[sensor].max,
                borderColor: 'red',
                label: { content: 'Max', enabled: true }
              }
            }
          }
        },
        scales: {
          x: {
            type: 'time',
            time: { unit: 'minute' },
            title: { display: true, text: 'Tiempo' }
          },
          y: {
            title: { display: true, text: 'Valor' }
          }
        }
      }
    });
  });
}

/* -------------------- 4. HISTOGRAMAS -------------------- */
function renderHistograms(data) {
  const sensores = ["temperatura", "humedad", "aire"];

  sensores.forEach(sensor => {
    const canvas = document.getElementById(`hist-${sensor}`);
    if (!canvas) return;

    const valores = data.filter(d => d.tipo === sensor).map(d => d.valor);
    if (valores.length === 0) return;

    const min = Math.min(...valores);
    const max = Math.max(...valores);
    const bins = 10;
    const step = (max - min) / bins;

    const histogram = Array(bins).fill(0);
    valores.forEach(v => {
      const idx = Math.min(bins - 1, Math.floor((v - min) / step));
      histogram[idx]++;
    });

    const labels = histogram.map((_, i) =>
      `${(min + i * step).toFixed(1)} - ${(min + (i + 1) * step).toFixed(1)}`
    );

    if (chartRefs[`hist-${sensor}`]) chartRefs[`hist-${sensor}`].destroy();

    chartRefs[`hist-${sensor}`] = new Chart(canvas, {
      type: "bar",
      data: {
        labels,
        datasets: [{
          label: `Distribución de ${sensor}`,
          data: histogram
        }]
      },
      options: {
        responsive: true,
        plugins: {
          title: { display: true, text: `Histograma de ${sensor}` }
        }
      }
    });
  });
}

/* -------------------- 5. SEMÁFORO POR ZONA -------------------- */
function renderSemaforos(data) {
  const sensores = ["temperatura", "humedad", "aire"];
  const zonas = ["centro", "parque", "zona_escolar"];

  zonas.forEach(zona => {
    sensores.forEach(sensor => {
      const lecturas = data.filter(d => d.tipo === sensor && d.zona === zona);
      if (!lecturas.length) return;

      const latest = lecturas.at(-1);
      const { min, max } = LIMITES[sensor];
      const fueraDeRango = latest.valor < min || latest.valor > max;

      const div = document.getElementById(`sem-${sensor}-${zona}`);
      if (div) {
        div.className = fueraDeRango ? "semaforo-alerta" : "semaforo-ok";
        div.innerHTML = `${latest.valor} ${latest.unidad}`;
      }
    });
  });
}

