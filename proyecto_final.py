import boto3
import time

ec2 = boto3.client("ec2")
s3 = boto3.client("s3")

print("[INFO] Creando VPC…")
vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")
vpc_id = vpc["Vpc"]["VpcId"]
print("[INFO] VPC:", vpc_id)

print("[INFO] Creando Key Pair…")
key = ec2.create_key_pair(KeyName="proyecto-key")
with open("proyecto-key.pem", "w") as file:
    file.write(key["KeyMaterial"])
print("[OK] Key pair creada: proyecto-key.pem\n")

print("[INFO] Creando Security Group…")
sg = ec2.create_security_group(
    GroupName="sg-proyecto-final",
    Description="Security Group para EC2",
    VpcId=vpc_id
)
sg_id = sg["GroupId"]
print("[OK] Security Group creado:", sg_id)

print("[INFO] Agregando reglas…")
ec2.authorize_security_group_ingress(
    GroupId=sg_id,
    IpPermissions=[
        {
            "IpProtocol": "tcp",
            "FromPort": 22,
            "ToPort": 22,
            "IpRanges": [{"CidrIp": "0.0.0.0/0"}]
        },
        {
            "IpProtocol": "tcp",
            "FromPort": 80,
            "ToPort": 80,
            "IpRanges": [{"CidrIp": "0.0.0.0/0"}]
        }
    ]
)
print("[OK] Reglas agregadas (SSH y HTTP).")

bucket_name = "bucket-proyecto-final-erick"
print("[INFO] Creando bucket S3…")
s3.create_bucket(
    Bucket=bucket_name,
    CreateBucketConfiguration={"LocationConstraint": "us-east-1"}
)
print("[OK] Bucket creado:", bucket_name)

print("[INFO] Creando instancia EC2…")
instance = ec2.run_instances(
    ImageId="ami-057a9f77fd28e08c5",
    InstanceType="t2.micro",
    KeyName="proyecto-key",
    MaxCount=1,
    MinCount=1,
    SecurityGroupIds=[sg_id]
)
instance_id = instance["Instances"][0]["InstanceId"]
print("[OK] EC2 creada:", instance_id)

print("[INFO] Esperando que arranque…")
time.sleep(45)

inst_info = ec2.describe_instances(InstanceIds=[instance_id])
ip_publica = inst_info["Reservations"][0]["Instances"][0]["PublicIpAddress"]
print("[OK] IP pública:", ip_publica)

print("\n===== RESUMEN =====")
print("EC2:", instance_id)
print("IP Pública:", ip_publica)
print("Security Group:", sg_id)
print("Key Pair: proyecto-key.pem")
print("S3 Bucket:", bucket_name)
print("===================")
