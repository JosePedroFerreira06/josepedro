import os
import csv
import uuid
from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_cors import CORS
import threading
import webbrowser

# --- Importações para Machine Learning ---
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib # Para salvar e carregar o modelo

app = Flask(__name__)
CORS(app)

# Nome do arquivo CSV para coleta de dados (para o formulário)
CSV_FILE = 'exoplanet_training_data.csv'
CSV_HEADERS = [
    'observation_id', 'stellar_magnitude', 'transit_depth', 'transit_duration',
    'orbital_period', 'stellar_temp_k', 'label'
]

# --- Configurações para o Modelo de Machine Learning ---
MODEL_FILE = 'random_forest_model.joblib'
# As características (features) que seu modelo de ML espera para fazer a previsão.
# ESTA LISTA DEVE SER CONSISTENTE com as colunas usadas no prepare_training_data.py!
ML_FEATURES = [
    'stellar_magnitude', # Mapeado para koi_kepmag ou similar
    'transit_depth',     # Mapeado para koi_depth
    'transit_duration',  # Mapeado para koi_duration
    'orbital_period',    # Mapeado para koi_period
    'stellar_temp_k'     # Mapeado para koi_steff
]
# A coluna alvo (o que queremos prever)
TARGET_COLUMN = 'label'

# Variáveis globais para armazenar o modelo treinado e as médias para imputação
trained_model = None
feature_means = {} # Armazenará as médias das features de treinamento para imputação

# --- Funções auxiliares para lidar com o CSV (Coleta de Dados) ---
def initialize_csv():
    """Cria o arquivo CSV com cabeçalhos se ele não existir."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)

def save_data_to_csv(data):
    """Salva um novo registro no arquivo CSV."""
    initialize_csv()
    with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writerow(data)

def load_data_from_csv():
    """Carrega todos os registros do arquivo CSV."""
    initialize_csv()
    records = []
    try:
        with open(CSV_FILE, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)
    except Exception as e:
        print(f"Erro ao carregar dados do CSV: {e}")
    return records

# --- Funções para Machine Learning ---
def train_and_save_model():
    """Carrega dados de treinamento, treina um modelo RandomForest e o salva."""
    global feature_means # Declara que vamos modificar a variável global feature_means
    print("Treinando modelo de Machine Learning...")
    try:
        df = pd.read_csv(CSV_FILE)

        # Converte a coluna 'label' para valores numéricos
        # 'exoplanet' vira 1, 'not_exoplanet' (ou qualquer outra coisa) vira 0
        df[TARGET_COLUMN] = df[TARGET_COLUMN].apply(lambda x: 1 if x == 'exoplanet' else 0)

        # Converte features para numéricas e lida com valores ausentes
        for feature in ML_FEATURES:
            df[feature] = pd.to_numeric(df[feature], errors='coerce')
        
        # Remove linhas que tenham NaN no label, e nas features essenciais para o treinamento.
        df_cleaned = df.dropna(subset=ML_FEATURES + [TARGET_COLUMN])

        if df_cleaned.empty:
            print("Erro: Não há dados suficientes com labels ou features válidas para treinar o modelo após a limpeza.")
            feature_means = {} # Limpa as médias se não houve treinamento
            return None

        X_full = df_cleaned[ML_FEATURES]
        y_full = df_cleaned[TARGET_COLUMN]

        # Verifica se há pelo menos duas classes para balanceamento
        if len(y_full.unique()) < 2:
            print("Erro: Apenas uma classe encontrada na coluna alvo após a limpeza. Não é possível treinar um classificador binário.")
            feature_means = {} # Limpa as médias se não houve treinamento
            return None

        # Calcula as médias das features de treinamento (para imputação futura)
        for feature in ML_FEATURES:
            mean_val = X_full[feature].mean()
            # Usa 0.0 como fallback se a média for NaN (aconteceria se uma coluna inteira fosse NaN)
            feature_means[feature] = mean_val if not pd.isna(mean_val) else 0.0 
            
        print("Médias das features calculadas para imputação:", feature_means)

        # Agora divide os dados para treinamento e teste
        X_train, X_test, y_train, y_test = train_test_split(X_full, y_full, test_size=0.2, random_state=42, stratify=y_full)

        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        print(f"Acurácia do modelo RandomForest: {accuracy_score(y_test, y_pred):.2f}")

        joblib.dump(model, MODEL_FILE)
        print(f"Modelo treinado salvo em {MODEL_FILE}")
        return model
    except FileNotFoundError:
        print(f"Arquivo de dados de treinamento '{CSV_FILE}' não encontrado. O modelo não será treinado.")
        feature_means = {}
        return None
    except Exception as e:
        print(f"Erro ao treinar ou salvar o modelo: {e}")
        feature_means = {}
        return None

def load_trained_model():
    """
    Carrega um modelo treinado previamente, se existir.
    Recalcula as médias das features de treinamento para imputação.
    """
    global feature_means # Declara que vamos modificar a variável global feature_means
    
    # Se o modelo ou o arquivo CSV não existirem, vamos para o treinamento.
    if not os.path.exists(MODEL_FILE) or not os.path.exists(CSV_FILE):
        print("Nenhum modelo ou arquivo CSV de treinamento encontrado. O modelo será treinado na inicialização.")
        return train_and_save_model()

    # Se ambos existirem, tentamos carregar e recalcular as médias.
    try:
        print(f"Carregando modelo de Machine Learning de {MODEL_FILE}...")
        model = joblib.load(MODEL_FILE)

        # Carrega o DF para calcular as médias novamente e preencher feature_means
        df = pd.read_csv(CSV_FILE)
        df[TARGET_COLUMN] = df[TARGET_COLUMN].apply(lambda x: 1 if x == 'exoplanet' else 0)
        for feature in ML_FEATURES:
            df[feature] = pd.to_numeric(df[feature], errors='coerce')
        df_cleaned = df.dropna(subset=ML_FEATURES + [TARGET_COLUMN])
        
        # Só recalcula as médias se tiver dados limpos e pelo menos duas classes
        if not df_cleaned.empty and len(df_cleaned[TARGET_COLUMN].unique()) >= 2:
            for feature in ML_FEATURES:
                mean_val = df_cleaned[feature].mean()
                feature_means[feature] = mean_val if not pd.isna(mean_val) else 0.0
            print("Médias das features recalculadas para imputação.")
            return model # Retorna o modelo carregado
        else:
            print("Dados de treinamento insuficientes (após limpeza) para recalcular médias ou o re-treino é necessário.")
            return train_and_save_model() # Se os dados atuais forem insuficientes, tenta treinar novamente
            
    except Exception as e:
        print(f"Erro ao carregar modelo ou CSV para recalcular médias: {e}. Tentando re-treinar o modelo.")
        return train_and_save_model() # Tenta treinar e salvar em caso de erro

# --- Rotas do Flask para Coleta e Visualização de Dados ---

@app.route('/', methods=['GET'])
def data_collection_form():
    """
    Rota principal que renderiza o formulário de coleta de dados (form.html).
    """
    return render_template('form.html', message=None, submitted_data=None)

@app.route('/submit_data', methods=['POST'])
def submit_exoplanet_data():
    """
    Recebe os dados do formulário, valida, processa e salva no CSV.
    """
    global trained_model # Declare que você quer modificar a variável global

    try:
        observation_id = request.form.get('observacao_id')
        stellar_magnitude = float(request.form['stellar_magnitude'])
        transit_depth = float(request.form['transit_depth'])
        transit_duration = float(request.form['transit_duration'])
        orbital_period = float(request.form['orbital_period'])
        stellar_temp_k = float(request.form['stellar_temp_k'])
        label = request.form['label']

        if not observation_id:
            observation_id = str(uuid.uuid4())

        new_record = {
            'observation_id': observation_id,
            'stellar_magnitude': stellar_magnitude,
            'transit_depth': transit_depth,
            'transit_duration': transit_duration,
            'orbital_period': orbital_period,
            'stellar_temp_k': stellar_temp_k,
            'label': label
        }

        save_data_to_csv(new_record)
        
        # Após salvar novos dados, re-treinar o modelo para que ele inclua os novos dados
        trained_model = train_and_save_model() # Agora esta linha modificará a variável global

        return render_template('form.html', message="Dados salvos com sucesso! O modelo ML foi atualizado.", submitted_data=new_record)

    except ValueError:
        return render_template('form.html', message="Erro: Por favor, insira valores numéricos válidos para os campos de número.", submitted_data=request.form), 400
    except KeyError as e:
        return render_template('form.html', message=f"Erro: Campo obrigatório faltando: {e}.", submitted_data=request.form), 400
    except Exception as e:
        return render_template('form.html', message=f"Erro interno ao salvar os dados: {e}", submitted_data=request.form), 500

@app.route('/view_data', methods=['GET'])
def view_collected_data():
    """
    Renderiza a página para exibir os dados coletados do CSV (view_data.html).
    """
    data_records = load_data_from_csv()
    return render_template('view_data.html', data_records=data_records, columns=CSV_HEADERS)


# --- Rota para a página de dados Kepler (o JS do frontend busca os dados) ---

@app.route('/kepler_api_data', methods=['GET'])
def kepler_api_data_page():
    """
    Renderiza a página HTML que irá buscar e exibir os dados da NASA (Kepler)
    usando JavaScript no frontend.
    """
    return render_template('kepler_planets.html')

# --- Novo Endpoint para Previsão de ML ---
@app.route('/api/predict_exoplanet_probability', methods=['POST'])
def predict_exoplanet_probability():
    global trained_model, feature_means # Acessa as variáveis globais

    if trained_model is None:
        return jsonify({"error": "Modelo de Machine Learning não treinado ou não carregado.", "probability": None}), 500
    
    # Verifica se as médias para imputação estão disponíveis
    # E se todas as ML_FEATURES estão presentes em feature_means
    if not feature_means or not all(f in feature_means for f in ML_FEATURES):
        return jsonify({"error": "Estatísticas de imputação (médias das features) não disponíveis. Verifique o treinamento do modelo.", "probability": None}), 500

    try:
        data = request.get_json()
        
        # Mapeamento dos campos da API da NASA para as features do modelo de ML
        # Assegure-se de que este mapeamento esteja correto com as FEATURES do seu modelo
        features_for_ml_raw = {
            'stellar_magnitude': data.get('koi_kepmag'),
            'transit_depth': data.get('koi_depth'),
            'transit_duration': data.get('koi_duration'),
            'orbital_period': data.get('koi_period'),
            'stellar_temp_k': data.get('koi_steff')
        }

        processed_features = {}
        for feature_name in ML_FEATURES:
            value = features_for_ml_raw.get(feature_name)
            
            # Tenta converter para float. Se falhar (ValueError) ou for None/N/A (TypeError), imputa.
            try:
                processed_features[feature_name] = float(value)
            except (ValueError, TypeError):
                # Imputa com a média calculada durante o treinamento
                # get() com valor padrão para segurança caso a feature_means não esteja completa
                imputed_value = feature_means.get(feature_name, 0.0) 
                processed_features[feature_name] = imputed_value
                print(f"Aviso: '{feature_name}' (valor '{value}') ausente/inválido para previsão. Imputando com a média: {imputed_value}")

        # Cria um DataFrame a partir dos dados recebidos
        input_df = pd.DataFrame([processed_features], columns=ML_FEATURES)
        
        # Adicionei logs para ajudar a depurar o que o modelo está recebendo
        print("Dados de entrada para o modelo (após processamento e imputação):")
        print(input_df)

        # Faz a previsão de probabilidade. predict_proba retorna as probabilidades para cada classe.
        # Assumimos que a classe 'exoplanet' (1) é a segunda na ordem.
        probabilities = trained_model.predict_proba(input_df)[0]
        exoplanet_probability = probabilities[1] # Probabilidade da classe 1 (exoplanet)

        print("Probabilidades brutas do modelo:", probabilities)
        print("Classes do modelo (0=não/possível exoplaneta, 1=exoplaneta):", trained_model.classes_)

        return jsonify({"probability": round(exoplanet_probability, 4)}), 200

    except Exception as e:
        print(f"Erro durante a previsão de ML: {e}")
        return jsonify({"error": f"Erro interno durante a previsão: {e}", "probability": None}), 500


# --- Bloco principal de execução ---
if __name__ == '__main__':
    initialize_csv() # Garante que o CSV exista para o treinamento inicial
    # O load_trained_model() agora cuida de verificar o CSV e recalcular feature_means
    trained_model = load_trained_model() 

    def open_browser():
        """Abre o navegador na página principal após um pequeno atraso."""
        webbrowser.open_new("http://127.0.0.1:5000/") 

    if app.debug: 
         # Se estiver em modo debug, abre o navegador automaticamente após 1 segundo.
         threading.Timer(1, open_browser).start()

    app.run(debug=True)
