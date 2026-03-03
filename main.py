from diagrams import Diagram, Cluster, Edge
from diagrams.aws.storage import S3, EBS
from diagrams.aws.compute import Lambda, EC2
from diagrams.aws.ml import Bedrock
from diagrams.aws.database import Database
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

with Diagram("Vulnerability AI Analysis System", show=False, direction="LR", graph_attr=graph_attr):

    
    # 1. NVD
    with Cluster("NVD Source"):
        nvd_src = Endpoint("(Public API)")
    
    # 2. FF
    with Cluster("FF Product Owner"):
        user = User("")

   

    # 3. THE AWS CLOUD & VPC BOUNDARY
    with Cluster("AWS Cloud"):
        with Cluster("VPC Infrastructure"):
            
            with Cluster("1. CVE Collection", graph_attr={"pencolor": "orange"}):
                # CVE Collection
                with Cluster("EC2"):
                    cve_ec2 = EC2("App")
                
                with Cluster("EBS"):
                    cve_rds = Database("CVE DB")
                    cve_ec2 - cve_rds

            # Ingestion Layer
            with Cluster("2. Ingestion & Processing", graph_attr={"bgcolor": "#f5faff", "pencolor": "#0073bb"}, direction="LR"):
                s3_docs = S3("S3 Bucket")
                
                with Cluster("RAG Pipeline", graph_attr={"pencolor": "green"}):
                    chunker = Lambda("Document\nChunker")
                    embedding = Bedrock("Bedrock\nEmbedding")
                    vector_db = AmazonOpensearchService("OpenSearch\n(Vector DB)")
                
         

            # 3. Analysis & Correlation Layer
            with Cluster("3. LLM Model", graph_attr={"bgcolor": "#f6fff6", "pencolor": "green"}):
                retriever = AmazonOpensearchService("Contextual\nRetriever")
                reasoning = Bedrock("Bedrock\nReasoning")

    # 4. Intelligence Output (Outside VPC)
    with Cluster("4. Vulnerability\n Analysis", graph_attr={"bgcolor": "#faf5ff", "pencolor": "purple"}):
        output = OfficeBuilding("AI Report")

    # --- Connections ---
    nvd_src >> Edge(style="dashed", color="orange") >> cve_ec2

    user >> Edge(label="Upload Docs\n Product Docs\n(Design, SBOM, Tech Stack)", style="dashed", color="blue") >> s3_docs
    
    s3_docs >> Edge(label="Event:\nUser Sync") >> chunker >> embedding >> vector_db
    # importer >> cve_ec2
    
    vector_db >> Edge(label="Query", style="dashed", color="green") >> retriever >> reasoning
    cve_rds >> Edge(label="", style="dashed", color="green") >> reasoning
    
    reasoning >> Edge(label="Generate", style="dashed", color="purple") >> output

print("Success! Diagram generated as 'avae_final_architecture.png'")