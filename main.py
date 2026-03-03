from diagrams import Diagram, Cluster, Edge
from diagrams.aws.storage import S3, EBS
from diagrams.aws.compute import Lambda, EC2
from diagrams.aws.ml import Bedrock
from diagrams.aws.database import RDS
from diagrams.aws.analytics import AmazonOpensearchService
from diagrams.aws.general import User, OfficeBuilding 
from diagrams.aws.network import Endpoint

graph_attr = {
    "fontsize": "20",
    "bgcolor": "white",
    "splines": "ortho",
    "nodesep": "1.0",
    "ranksep": "1.5"
}

with Diagram("AVAE_Final_Architecture", show=False, direction="LR", graph_attr=graph_attr):

    # 1. OUTSIDE VPC: Architect and NVD Source
    with Cluster("FF Product Owner"):
        user = User("")

    # 1. OUTSIDE VPC: Architect and NVD Source
    with Cluster("Outside AWS VPC (Public Internet)"):
        nvd_src = Endpoint("NVD/CVE Source\n(Public API)")

    # 2. THE AWS CLOUD & VPC BOUNDARY
    with Cluster("AWS Cloud"):
        with Cluster("VPC Infrastructure"):
            
            # Ingestion Layer
            with Cluster("2. Ingestion & Processing", graph_attr={"bgcolor": "#f5faff", "pencolor": "#0073bb"}):
                s3_docs = S3("S3\nArchitecture Docs")
                
                with Cluster("RAG Pipeline", graph_attr={"pencolor": "orange"}):
                    chunker = Lambda("Document Chunker")
                    embedding = Bedrock("Bedrock Embedding")
                    vector_db = AmazonOpensearchService("OpenSearch (Vector DB)")
                
                with Cluster("NVD/CVE Mirroring", graph_attr={"pencolor": "orange"}):
                    importer = Lambda("CVE Importer")
                    # Database Stack: RDS on EC2 with EBS storage
                    with Cluster("Database Stack"):
                        cve_ec2 = EC2("EC2 Hosting DB")
                        cve_rds = RDS("RDS Instance")
                        cve_ebs = EBS("EBS Volume")
                        cve_ec2 - cve_rds - cve_ebs

            # 3. Analysis & Correlation Layer
            with Cluster("3. Analysis & Correlation", graph_attr={"bgcolor": "#f6fff6", "pencolor": "green"}):
                retriever = AmazonOpensearchService("Contextual Retriever")
                reasoning = Bedrock("Bedrock Reasoning")

    # 4. Intelligence Output (Outside VPC)
    with Cluster("4. Intelligence Output", graph_attr={"bgcolor": "#faf5ff", "pencolor": "purple"}):
        generator = OfficeBuilding("Report Generator")
        output = OfficeBuilding("Vulnerability Report")

    # --- Connections ---
    user >> Edge(label="Upload Docs", style="dashed", color="blue") >> s3_docs
    nvd_src >> Edge(label="Fetch/Sync", style="dashed", color="orange") >> importer
    
    s3_docs >> Edge(label="S3 Event Trigger") >> chunker >> embedding >> vector_db
    importer >> cve_ec2
    
    vector_db >> Edge(label="Query", style="dashed", color="green") >> retriever >> reasoning
    cve_rds >> Edge(label="Reference", style="dashed", color="green") >> reasoning
    
    reasoning >> Edge(label="Generate", color="purple") >> generator >> output

print("Success! Diagram generated as 'avae_final_architecture.png'")