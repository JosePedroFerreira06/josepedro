document.addEventListener('DOMContentLoaded', () => {
    // Dados simulados de exoplanetas de Kepler
    // Para um sistema real, você buscaria esses dados de uma API
    // e o campo 'ml_probability' viria do seu modelo de Machine Learning.
    const exoplanetData = [
        {
            id: "KOI-1.01", name: "Kepler-1b (HAT-P-7b)", status: "Confirmado", period: 2.2047, radius: 1.36, temp: 2730, year: 2009, distance: 1044, ml_probability: 0.99
        },
        {
            id: "KOI-2.01", name: "Kepler-2b (HAT-P-11b)", status: "Confirmado", period: 4.8878, radius: 0.422, temp: 900, year: 2009, distance: 123, ml_probability: 0.98
        },
        {
            id: "KOI-3.01", name: "Kepler-3b (HAT-P-7b)", status: "Confirmado", period: 2.2047, radius: 1.36, temp: 2730, year: 2009, distance: 1044, ml_probability: 0.99
        },
        {
            id: "KOI-4.01", name: "Kepler-4b", status: "Confirmado", period: 3.2137, radius: 0.357, temp: 1650, year: 2010, distance: 1700, ml_probability: 0.97
        },
        {
            id: "KOI-5.01", name: "Kepler-5b", status: "Confirmado", period: 3.5485, radius: 1.43, temp: 1868, year: 2010, distance: 2000, ml_probability: 0.99
        },
        {
            id: "KOI-952.01", name: "Kepler-22b", status: "Confirmado", period: 289.86, radius: 2.38, temp: 262, year: 2011, distance: 620, ml_probability: 0.96
        },
        {
            id: "KOI-3010.01", name: "Kepler-186f", status: "Confirmado", period: 130.0, radius: 1.11, temp: 220, year: 2014, distance: 500, ml_probability: 0.95
        },
        {
            id: "KOI-7923.01", name: "KOI-7923.01", status: "Candidato", period: 10.1, radius: 0.8, temp: 280, year: 2018, distance: 800, ml_probability: 0.72
        },
        {
            id: "KOI-8000.01", name: "KOI-8000.01", status: "Candidato", period: 5.0, radius: 0.2, temp: 350, year: 2018, distance: 450, ml_probability: 0.65
        },
        {
            id: "KOI-8001.01", name: "KOI-8001.01", status: "Candidato", period: 2.1, radius: 0.15, temp: 400, year: 2018, distance: 300, ml_probability: 0.58
        },
        {
            id: "KOI-8002.01", name: "KOI-8002.01", status: "Candidato", period: 30.5, radius: 1.1, temp: 250, year: 2018, distance: 700, ml_probability: 0.88
        },
        {
            id: "KOI-8003.01", name: "KOI-8003.01", status: "Falso Positivo", period: 0.8, radius: 0.05, temp: 1200, year: 2018, distance: 200, ml_probability: 0.12
        },
        {
            id: "KOI-8004.01", name: "KOI-8004.01", status: "Candidato", period: 60.0, radius: 0.9, temp: 300, year: 2018, distance: 900, ml_probability: 0.80
        }
    ];

    const exoplanetList = document.getElementById('exoplanet-list');
    const modal = document.getElementById('exoplanet-modal');
    const closeButton = document.querySelector('.close-button');

    const modalName = document.getElementById('modal-name');
    const modalStatus = document.getElementById('modal-status');
    const modalPeriod = document.getElementById('modal-period');
    const modalRadius = document.getElementById('modal-radius');
    const modalTemp = document.getElementById('modal-temp');
    const modalYear = document.getElementById('modal-year');
    const modalDistance = document.getElementById('modal-distance');
    const modalProbability = document.getElementById('modal-probability');
    const probabilityBar = document.getElementById('probability-bar');

    // Função para renderizar a lista de exoplanetas
    function renderExoplanetList() {
        exoplanetList.innerHTML = ''; // Limpa o "Carregando..."
        exoplanetData.forEach(exoplanet => {
            const listItem = document.createElement('li');
            listItem.innerHTML = `
                <span>${exoplanet.name}</span>
                <span>(${exoplanet.status})</span>
            `;
            // Armazenamos o objeto exoplanet diretamente no elemento DOM para fácil acesso
            listItem.dataset.exoplanet = JSON.stringify(exoplanet);
            exoplanetList.appendChild(listItem);
        });
    }

    // Função para abrir o modal
    function openModal(exoplanet) {
        modalName.textContent = exoplanet.name;
        modalStatus.textContent = exoplanet.status;
        modalPeriod.textContent = exoplanet.period.toFixed(2);
        modalRadius.textContent = exoplanet.radius.toFixed(2);
        modalTemp.textContent = exoplanet.temp ? exoplanet.temp.toLocaleString() : 'N/A';
        modalYear.textContent = exoplanet.year;
        modalDistance.textContent = exoplanet.distance ? exoplanet.distance.toLocaleString() : 'N/A';

        // Formata a probabilidade para porcentagem e aplica cor
        const probability = exoplanet.ml_probability * 100;
        modalProbability.textContent = `${probability.toFixed(2)}%`;

        // Altera a cor do texto da probabilidade baseado no valor
        if (probability >= 80) {
            modalProbability.style.color = '#6aab9c'; // High probability (greenish)
        } else if (probability >= 50) {
            modalProbability.style.color = '#f7d057'; // Medium probability (yellowish)
        } else {
            modalProbability.style.color = '#e94560'; // Low probability (reddish)
        }

        // Atualiza a barra de probabilidade
        probabilityBar.style.width = `${probability}%`;
        probabilityBar.style.backgroundColor = modalProbability.style.color; // Usa a mesma cor do texto
        probabilityBar.textContent = `${probability.toFixed(0)}%`; // Mostra % dentro da barra

        modal.style.display = 'block'; // Mostra o modal
    }

    // Função para fechar o modal
    function closeModal() {
        modal.style.display = 'none';
    }

    // Event Listeners

    // Lidar com cliques nos itens da lista (usando delegação de evento)
    exoplanetList.addEventListener('click', (event) => {
        const listItem = event.target.closest('li'); // Encontra o li mais próximo do clique
        if (listItem && listItem.dataset.exoplanet) {
            const exoplanet = JSON.parse(listItem.dataset.exoplanet);
            openModal(exoplanet);
        }
    });

    // Lidar com clique no botão de fechar do modal
    closeButton.addEventListener('click', closeModal);

    // Lidar com cliques fora do modal para fechá-lo
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            closeModal();
        }
    });

    // Inicializa a lista ao carregar a página
    renderExoplanetList();
});