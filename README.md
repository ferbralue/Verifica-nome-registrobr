# Verificador de nomes no Registro.br

Programa web local para checar, de uma só vez, se vários nomes de empresa estão disponíveis como domínio `.com.br`, `.net.br` ou `.br`.

Usa o serviço RDAP oficial do Registro.br (`https://rdap.registro.br`). Só depende da biblioteca padrão do Python.

## Como usar

```bash
python app.py
```

Abra http://localhost:8000, cole um nome por linha, escolha as extensões e clique em **Verificar**.

## Recursos

- Remove acentos, espaços e caracteres inválidos (`Café do Vale` vira `cafedovale.com.br`)
- Mostra se cada domínio está disponível ou registrado, com a data de expiração
- Valida o tamanho do nome (2 a 26 caracteres)
- Consulta 3 domínios por vez e tenta de novo se houver limite de acesso (HTTP 429)
- Exporta os resultados em CSV

## Requisitos

Python 3.8 ou mais novo, com acesso à internet.

## Aviso

"Disponível" vale só para o domínio. Confira também o nome na Junta Comercial e a marca no INPI antes de abrir a empresa.

## Licença

MIT
