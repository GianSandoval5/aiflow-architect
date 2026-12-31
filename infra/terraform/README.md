# Azure infrastructure baseline

Creates a resource group, AKS, ACR, AcrPull assignment and Log Analytics workspace. No resources are deployed automatically. The workspace is not yet connected to AKS. PostgreSQL, secrets management, networking hardening and model hosting are separate deployment work.

From a new terminal, inside the repository's infra/terraform directory:

    az login
    cp terraform.tfvars.example terraform.tfvars
    # Edit subscription ID and globally unique registry name.
    terraform init
    terraform fmt -check
    terraform validate
    terraform plan -out=dev.tfplan

Review costs, quotas and permissions before applying. AKS nodes incur charges. Do not commit state or credentials. Local state is for development only; configure a protected remote backend before team use.
