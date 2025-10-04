<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dados Coletados de Exoplanetas</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #e0f2f7;
            color: #333;
            display: flex;
            flex-direction: column;
            align-items: center;
            min-height: 100vh;
        }
        .container {
            max-width: 90%;
            width: 100%;
            margin: 20px auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-top: 5px solid #007bff;
        }
        h1 {
            text-align: center;
            color: #007bff;
            margin-bottom: 25px;
            font-size: 2em;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
        }
        th {
            background-color: #f2f2f2;
            font-weight: bold;
            color: #555;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        tr:hover {
            background-color: #f0f8ff;
        }
        .message {
            padding: 12px;
            margin-top: 20px;
            border-radius: 6px;
            text-align: center;
            font-weight: bold;
            font-size: 1em;
            background-color: #fff3cd;
            color: #856404;
            border: 1px solid #ffeeba;
        }
        .footer-links {
            margin-top: 30px;
            text-align: center;
            font-size: 0.9em;
            width: 100%; /* Garante que ocupe a largura total */
            max-width: 90%; /* Para alinhar com o container */
        }
        .footer-links a {
            color: #007bff;
            text-decoration: none;
            margin: 0 10px;
        }
        .footer-links a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Dados Coletados para Treinamento de ML</h1>

        {% if message %}
            <p class="message">{{ message }}</p>
        {% endif %}

        {% if data_records %}
        <table>
            <thead>
                <tr>
                    {% for col in columns %}
                        <th>{{ col.replace('_', ' ').title() }}</th> {# Formata nomes de coluna para melhor leitura #}
                    {% endfor %}
                </tr>
            </thead>
            <tbody>
                {% for record in data_records %}
                    <tr>
                        {% for col in columns %}
                            <td>{{ record[col] if record[col] is not none else '-' }}</td>
                        {% endfor %}
                    </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
            {% if not message %}<p class="message">Nenhum dado coletado ainda. Use o formulário na página inicial para começar!</p>{% endif %}
        {% endif %}
    </div>
    <div class="footer-links">
        <a href="/">Coletar Novos Dados</a> |
        <a href="/view_data">Visualizar Dados Coletados</a> |
        <a href="/kepler_api_data">Ver Dados NASA API</a>
    </div>
</body>
</html>
