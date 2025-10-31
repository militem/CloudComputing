import boto3

# 1. Inicialización del cliente SNS
# ==================================
REGION = 'us-east-1'  # ¡Asegúrate de usar tu región!
EMAIL_DESTINO = 'tu.correo.aqui@ejemplo.com'  # ¡REEMPLAZA ESTO CON TU EMAIL!
NOMBRE_TEMA = 'NotificacionDeMiApp'
ASUNTO_MENSAJE = 'Alerta Importante'
CUERPO_MENSAJE = 'El servicio ha detectado una anomalía crítica. Revisar de inmediato.'

sns_client = boto3.client('sns', region_name=REGION)

# 2. Crear el Tema (Topic)
# ========================
try:
    response_topic = sns_client.create_topic(Name=NOMBRE_TEMA)
    topic_arn = response_topic['TopicArn']
    print(f"✅ Tema creado con ARN: {topic_arn}")
except Exception as e:
    print(f"❌ Error al crear el tema: {e}")
    # Si el tema ya existe, búscalo para obtener su ARN
    topic_arn = f"arn:aws:sns:{REGION}:ID_DE_TU_CUENTA:{NOMBRE_TEMA}" # Esto es una suposición, mejor buscarlo si falla.
    # En un entorno real se recomienda usar el recurso o buscar por nombre si create_topic falla.
    # Para este ejemplo, asumiremos que se creó o ya se tiene el ARN si la creación falla.


# 3. Suscribir el Email al Tema (Protocolo: 'email')
# ==================================================
if topic_arn:
    try:
        response_sub = sns_client.subscribe(
            TopicArn=topic_arn,
            Protocol='email',  # Protocolo para enviar a una dirección de correo
            Endpoint=EMAIL_DESTINO,
            ReturnSubscriptionArn=True
        )
        print(f"➕ Solicitud de suscripción enviada al email: {EMAIL_DESTINO}")
        print("🚨 ¡Paso CRÍTICO!: El destinatario debe CONFIRMAR la suscripción en su bandeja de entrada.")
    except Exception as e:
        print(f"❌ Error al suscribir el email: {e}")


# 4. Publicar el Mensaje (El mensaje se envía a los suscriptores CONFIRMADOS)
# ===========================================================================
    try:
        response_publish = sns_client.publish(
            TopicArn=topic_arn,
            Subject=ASUNTO_MENSAJE,
            Message=CUERPO_MENSAJE,
            # También puedes enviar un JSON para diferentes protocolos:
            # MessageStructure='json',
            # Message='{"default": "...", "email": "..."}'
        )
        print(f"✉️ Mensaje publicado con ID: {response_publish['MessageId']}")
    except Exception as e:
        print(f"❌ Error al publicar el mensaje: {e}")