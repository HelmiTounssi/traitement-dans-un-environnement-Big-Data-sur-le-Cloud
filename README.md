# Projet: "Fruits!" - Traitement Big Data sur le Cloud

Ce projet est réalisé dans le cadre d'une mission visant à mettre en place les premières briques d'un pipeline de traitement de données Big Data sur le cloud AWS pour la start-up AgriTech "Fruits!". L'objectif final est de développer un moteur de classification d'images de fruits pour une application mobile.

Ce README documente l'architecture choisie, la méthodologie de traitement des données, les instructions pour répliquer l'environnement, et la structure du projet.

## 1. Contexte de la Mission

La start-up "Fruits!" souhaite sensibiliser le public à la biodiversité en créant une application mobile capable d'identifier un fruit à partir d'une photo.

En tant que Data Scientist, ma mission est de reprendre les travaux initiaux d'un alternant (un notebook PySpark) et de construire une chaîne de traitement de données (data pipeline) robuste et scalable sur AWS, prête à gérer une augmentation rapide du volume de données.

L'objectif n'est pas l'entraînement final du modèle, mais la mise en place de l'architecture Big Data (EMR, S3) et l'enrichissement du script PySpark.

## 2. Structure du Projet

Le projet suit une structure standard pour les projets de science des données afin d'assurer l'organisation, la reproductibilité et la maintenabilité.

```
.
├── README.md                   # Ce fichier.
├── data/                       # Données brutes et traitées.
│   ├── raw/                    # Données originales, non modifiées.
│   └── processed/              # Données nettoyées et transformées.
├── notebooks/                  # Notebooks d'exploration, de développement et de démonstration.
│   ├── HELMI_BEN_ABDALLAH_1_notebook_032024.ipynb
│   └── HELMI_BEN_ABDALLAH_1_notebook_Spark_Local._032024.ipynb
├── src/                        # Code source du projet (scripts Python, modules, etc.).
│   └── pipeline.py             # Exemple de script pour le pipeline de traitement.
├── models/                     # Modèles entraînés, poids de modèles pré-entraînés.
├── reports/                    # Rapports d'analyse, présentations, résultats.
├── docs/                       # Documentation additionnelle, images, commandes utiles.
│   ├── HELMI_BEN_ABDALLAH_3_presentation_032024.pdf
│   ├── P8_HELMI_BEN_ABDALLAH_2_images_032024.png
│   └── commandes pour connecter sur EMR&S3 AWS
└── requirements.txt            # Dépendances du projet.
```

## 3. Architecture de la Solution

L'architecture est conçue pour être scalable et répondre aux futures augmentations de volume de données, tout en respectant les contraintes RGPD.

### Stockage (Data Lake) : Amazon S3 (Simple Storage Service)
*   Utilisé pour stocker le jeu de données initial (images), les résultats intermédiaires, et les scripts.
*   **Conformité RGPD** : Les buckets sont configurés pour être hébergés dans une région européenne (ex: `eu-west-3` pour Paris).

### Traitement (Moteur Big Data) : Amazon EMR (Elastic MapReduce)
*   Un cluster EMR est provisionné à la demande pour exécuter les traitements distribués.
*   **Composants** : Spark (via PySpark) pour le traitement des données.

### Développement : Notebook EMR (ou local + S3)
*   Le notebook PySpark est développé et exécuté, connecté au cluster EMR qui accède aux données sur S3.

### Sécurité : AWS IAM (Identity and Access Management)
*   Des rôles IAM spécifiques sont créés pour que le cluster EMR ait les permissions nécessaires (lecture/écriture) sur les buckets S3 désignés.

## 4. Description du Pipeline de Traitement (PySpark)

Le traitement principal est réalisé via un script PySpark, basé sur le notebook de l'alternant. Ce script a été complété par deux étapes cruciales pour préparer le passage à l'échelle de l'inférence de modèle.

Le pipeline suit les étapes suivantes :

1.  **Initialisation** : Configuration de la session Spark.
2.  **Chargement des Données** : Lecture des données (images et labels) depuis le bucket S3.
3.  **Prétraitement & Feature Engineering** : (Basé sur le notebook initial) Application des transformations nécessaires aux images.
4.  **Diffusion du Modèle (Ajout)** :
    *   Les poids d'un modèle TensorFlow pré-entraîné (ex: MobileNetV2) sont chargés.
    *   Utilisation de la fonction `spark.sparkContext.broadcast()` pour diffuser efficacement ces poids sur tous les nœuds (executors) du cluster EMR.
    *   **Note** : Cette étape est essentielle pour l'inférence distribuée, évitant que chaque nœud ne recharge le modèle individuellement.
5.  **Inférence/Extraction de Caractéristiques** : Application du modèle diffusé pour extraire les features (caractéristiques) de chaque image.
6.  **Réduction de Dimension (Ajout)** :
    *   Application d'un algorithme de PCA (Analyse en Composantes Principales) en utilisant `pyspark.ml.feature.PCA`.
    *   **Note** : Cette étape permet de réduire la dimensionnalité des features extraites, optimisant le stockage et les futurs calculs d'entraînement.
7.  **Sauvegarde des Résultats** : Les données transformées (résultats de la PCA) sont sauvegardées sur S3 pour une utilisation future.

## 5. Instructions de Déploiement et d'Exécution

### Prérequis
*   Un compte AWS.
*   AWS CLI configuré (recommandé).
*   Un bucket S3 (ex: `s3://mon-bucket-fruits/`) créé dans une région européenne (ex: `eu-west-3`).

### Étapes
1.  **Préparation de S3** :
    *   Télécharger et décompresser le jeu de données.
    *   Uploader les données (ex: dossiers `Training` et `Test`) sur votre bucket S3 (ex: `s3://mon-bucket-fruits/data/`).
    *   Uploader le notebook PySpark complété (ex: `s3://mon-bucket-fruits/notebooks/`).
2.  **Lancement du Cluster EMR** :
    *   Se rendre dans la console AWS EMR.
    *   **IMPORTANT** : Sélectionner une région européenne (ex: Paris `eu-west-3`) pour la conformité RGPD.
    *   Créer un cluster avec les configurations de base, en veillant à inclure Spark.
    *   Associer les rôles IAM nécessaires pour que le cluster puisse accéder à S3.
3.  **Exécution du Notebook** :
    *   Connecter un Notebook EMR au cluster en cours d'exécution.
    *   Ouvrir le notebook PySpark (préalablement chargé sur S3 ou uploadé).
    *   Exécuter les cellules pas à pas.

### ⚠️ Gestion des Coûts (FinOps)
**Attention** : Les services AWS EMR sont facturés à l'utilisation. Un cluster laissé ouvert peut engendrer des coûts significatifs.

**BONNE PRATIQUE** : Ne maintenir le cluster EMR opérationnel que pendant les phases de test et de démonstration.

**TERMINER LE CLUSTER** : Toujours terminer (`Terminate`) le cluster EMR depuis la console AWS dès que les traitements sont validés.

## 5.4 Commandes AWS CLI Utiles

Voici une collection de commandes AWS CLI et d'informations utiles pour interagir avec S3 et EMR.

### Gestion des buckets S3

```bash
# Créer un nouveau bucket S3 (remplacer 'p8-data-hba' par le nom de votre bucket)
aws s3 mb s3://p8-data-hba

# Lister les buckets S3
aws s3 ls

# Synchroniser des fichiers locaux vers un bucket S3 (ex: uploader le dossier 'Test')
aws s3 sync . s3://p8-data-hba/Test
```

### Configuration Jupyter sur EMR

Pour persister les notebooks sur S3, utilisez la configuration suivante lors de la création du cluster EMR :

```json
[
  {
    "classification": "jupyter-s3-conf",
    "properties": {
      "s3.persistence.bucket": "p8-data-hba",
      "s3.persistence.enabled": "true"
    }
  }
]
```

### Logs EMR pour le dépannage

Les logs EMR sont stockés sur S3 à l'emplacement suivant (remplacer l'ID de compte et la région si nécessaire) :

```
s3://aws-logs-905418437929-eu-west-3/elasticmapreduce
```

### Connexion SSH au cluster EMR (pour interface graphique)

Pour ouvrir un tunnel SSH et accéder aux interfaces graphiques des services EMR (ex: Spark UI, Hadoop UI), utilisez la commande suivante (remplacer l'adresse EC2 par celle de votre nœud maître EMR) :

```bash
ssh -D 5555 hadoop@ec2-52-47-134-42.eu-west-3.compute.amazonaws.com
```

Pour faciliter la connexion SSH, ajoutez votre clé SSH au fichier de configuration SSH (`~/.ssh/config`) :

```
Host *.compute.amazonaws.com
IdentityFile ~/.ssh/emrClusterP8.pem
```

### Login Jupyter Web Hub sur AWS

Connectez-vous avec les informations par défaut :
- **login**: `jovyan`
- **password**: `jupyter`

### Script Bootstrap pour EMR

Ce script installe les dépendances Python nécessaires sur tous les nœuds du cluster EMR. Uploadez-le sur S3 (ex: `s3://p8-data-hba/bootstrap.sh`) et référencez-le lors de la création du cluster.

```bash
#!/bin/bash
sudo python3 -m pip install -U setuptools
sudo python3 -m pip install -U pip
sudo python3 -m pip install wheel
sudo python3 -m pip install pillow
sudo python3 -m pip install pandas
sudo python3 -m pip install pyarrow
sudo python3 -m pip install boto3
sudo python3 -m pip install s3fs
sudo python3 -m pip install fsspec
sudo python3 -m pip install tensorflow
sudo python3 -m pip install sagemaker
```

### Création du cluster EMR via AWS CLI

Exemple de commande pour créer un cluster EMR avec les configurations spécifiées (remplacer les ARN de rôles, IDs de sécurité, SubnetId, et noms de bucket/clé SSH par les vôtres) :

```bash
aws emr create-cluster \
 --name "Mon clusterv1" \
 --log-uri "s3://aws-logs-905418437929-eu-west-3/elasticmapreduce" \
 --release-label "emr-6.7.0" \
 --service-role "arn:aws:iam::905418437929:role/service-role/AmazonEMR-ServiceRole-20240506T172723" \
 --managed-scaling-policy '{"ComputeLimits":{"UnitType":"Instances","MinimumCapacityUnits":2,"MaximumCapacityUnits":20,"MaximumOnDemandCapacityUnits":20,"MaximumCoreCapacityUnits":20}}' \
 --ec2-attributes '{"InstanceProfile":"AmazonEMR-InstanceProfile-20240506T172707","EmrManagedMasterSecurityGroup":"sg-0c81a5c6b962cd23f","EmrManagedSlaveSecurityGroup":"sg-0e25bd2af8bc7718f","KeyName":"emrClusterP8","AdditionalMasterSecurityGroups":[],"AdditionalSlaveSecurityGroups":[],"SubnetId":"subnet-0192ac256f7dd754e"}' \
 --tags 'for-use-with-amazon-emr-managed-policies=true' \
 --applications Name=JupyterHub Name=Spark Name=Zeppelin \
 --configurations '[{"Classification":"jupyter-s3-conf","Properties":{"s3.persistence.bucket":"p8-data-hba","s3.persistence.enabled":"true"}}]' \
 --instance-groups '[{"InstanceCount":1,"InstanceGroupType":"CORE","Name":"Unité principale","InstanceType":"m5.xlarge","EbsConfiguration":{"EbsBlockDeviceConfigs":[{"VolumeSpecification":{"VolumeType":"gp2","SizeInGB":32},"VolumesPerInstance":2}]}},{"InstanceCount":1,"InstanceGroupType":"MASTER","Name":"Primaire","InstanceType":"m5.xlarge","EbsConfiguration":{"EbsBlockDeviceConfigs":[{"VolumeSpecification":{"VolumeType":"gp2","SizeInGB":32},"VolumesPerInstance":2}]}},{"InstanceCount":1,"InstanceGroupType":"TASK","Name":"Tâche - 1","InstanceType":"m5.xlarge","EbsConfiguration":{"EbsBlockDeviceConfigs":[{"VolumeSpecification":{"VolumeType":"gp2","SizeInGB":32},"VolumesPerInstance":2}]}}]' \
 --bootstrap-actions '[{"Args":[],"Name":"hhhh","Path":"s3://p8-data-hba/bootstrap.sh"}]' \
 --scale-down-behavior "TERMINATE_AT_TASK_COMPLETION" \
 --auto-termination-policy '{"IdleTimeout":3600}' \
 --region "eu-west-3"
```
