import boto3

# --- ⚙️ Configuración ---
REGION = 'us-east-1' # Cambia a tu región
API_NAME = 'MiHttpApiConBoto3'
FUNCTION_ARN = 'ARN_DE_TU_FUNCION_LAMBDA'  # ¡REEMPLAZA ESTO!

# --- 🚀 Inicialización ---
apigw_client = boto3.client('apigatewayv2', region_name=REGION)
lambda_client = boto3.client('lambda', region_name=REGION)

# ----------------------------------------------------------------------
# PASO A: Creación de la API HTTP
# ----------------------------------------------------------------------
print(f"1. Creando API Gateway HTTP: {API_NAME}...")
try:
    response_api = apigw_client.create_api(
        Name=API_NAME,
        ProtocolType='HTTP',  # Define el tipo como HTTP API
        Target='http://example.com' # Un valor de marcador de posición temporal
    )
    api_id = response_api['ApiId']
    api_endpoint = response_api['ApiEndpoint']
    print(f"API Creada. ID: {api_id}, Endpoint: {api_endpoint}")

except Exception as e:
    print(f"Error al crear la API: {e}")
    exit()

# ----------------------------------------------------------------------
# PASO B: Conceder Permisos a API Gateway para Invocar Lambda
# ----------------------------------------------------------------------
# Este paso es crucial para que la integración funcione.
# Le dice a Lambda que la API Gateway puede llamarla.
try:
    source_arn = f"arn:aws:execute-api:{REGION}:*:*/*" # Este es el ARN de SourceArn
    
    # Añadimos un permiso para que la API Gateway pueda llamar a la función
    lambda_client.add_permission(
        FunctionName=FUNCTION_ARN,
        StatementId=f'{api_id}-invocation',
        Action='lambda:InvokeFunction',
        Principal='apigateway.amazonaws.com',
        SourceArn=source_arn
    )
    print("2. Permiso de invocación Lambda concedido a API Gateway.")
except Exception as e:
    # A veces falla si el permiso ya existe, se puede ignorar en ese caso.
    print(f"2. Advertencia/Error al añadir permiso Lambda: {e}")


# ----------------------------------------------------------------------
# PASO C: Crear la Integración (Conexión entre API y Lambda)
# ----------------------------------------------------------------------
INTEGRATION_NAME = f'{API_NAME}-LambdaIntegration'
try:
    response_integration = apigw_client.create_integration(
        ApiId=api_id,
        IntegrationType='AWS_PROXY',  # Integración nativa (proxy) para Lambda
        IntegrationMethod='POST',     # El método que API Gateway usará para llamar a Lambda
        IntegrationUri=f'arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/{FUNCTION_ARN}/invocations',
        PayloadFormatVersion='2.0'    # Formato moderno para HTTP APIs
    )
    integration_id = response_integration['IntegrationId']
    print(f"3. Integración Lambda creada. ID: {integration_id}")

except Exception as e:
    print(f"3. Error al crear la integración: {e}")
    # Si falla, borra la API y sal
    apigw_client.delete_api(ApiId=api_id)
    exit()

# ----------------------------------------------------------------------
# PASO D: Crear la Ruta (Route) y el Stage (Despliegue)
# ----------------------------------------------------------------------
# Define la URL y el método que los usuarios externos usarán (GET /mi-ruta)
ROUTE_KEY = 'GET /mi-ruta' 
STAGE_NAME = '$default' # El Stage por defecto, mapea a la URL base

try:
    # 1. Crear la Ruta
    apigw_client.create_route(
        ApiId=api_id,
        RouteKey=ROUTE_KEY,
        Target=f'integrations/{integration_id}' # Apunta a la integración creada
    )
    print(f"4.1 Ruta creada: {ROUTE_KEY} -> Integración ID: {integration_id}")

    # 2. Crear/Actualizar el Stage (Despliegue)
    # En HTTP APIs, el stage '$default' se crea automáticamente con la ruta, 
    # pero a veces es necesario un despliegue explícito si se usa un Stage con nombre.
    apigw_client.create_stage(
        ApiId=api_id,
        StageName=STAGE_NAME,
        AutoDeploy=True # Despliega automáticamente al crear/actualizar la ruta
    )
    
    # 3. Mostrar el Endpoint final
    final_url = f"{api_endpoint}/mi-ruta"
    print(f"\n¡API Gateway HTTP API CREADA Y DESPLEGADA!")
    print(f"   Endpoint de prueba: **{final_url}**")
    print(f"   Método HTTP: **GET**")

except Exception as e:
    print(f"4. Error al crear la ruta o el stage: {e}")