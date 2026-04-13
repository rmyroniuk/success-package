"""
Package data: Training AI Models with SAP AI Core & AI Launchpad
"""

PACKAGE = {
    "cover_title": "Training AI Models with SAP AI Core & AI Launchpad",
    "cover_subtitle": "SAP Business Technology Platform Success Package",
    "cover_team": "Advanced Layer Product Management",
    "cover_date": "April 2026",
    "summary_title": "BTP Artificial Intelligence \u2013 Training AI Models with SAP AI Core & AI Launchpad",
    "summary_title_display": "BTP Artificial Intelligence \u2013 Training AI Models",
    "description": (
        "The Training AI Models with SAP AI Core & AI Launchpad Success Package equips "
        "organizations with the knowledge and architecture to build, fine-tune, and "
        "operationalize custom large language models (LLMs) on SAP Business Technology "
        "Platform. This engagement covers the end-to-end model development lifecycle \u2014 "
        "from environment setup and dataset preparation, through pipeline configuration "
        "and training execution, to artifact management and production deployment. "
        "Leveraging SAP AI Core as the scalable training and inference runtime and "
        "SAP AI Launchpad as the operational control plane, organizations gain the "
        "foundation needed to develop proprietary AI capabilities grounded in enterprise "
        "data, aligned to business context, and governed under SAP BTP security and "
        "compliance standards."
    ),
    "business_value": [
        "Accelerated development of domain-specific AI models tailored to enterprise data and terminology",
        "Reduced dependency on third-party models through custom-trained, organizationally owned AI assets",
        "Improved model accuracy and relevance through fine-tuning on proprietary business data",
        "Scalable, governed model training infrastructure aligned to SAP BTP security and compliance standards",
        "Streamlined MLOps lifecycle with centralized artifact management, versioning, and deployment control",
        "Faster time-to-production through structured pipelines, reusable executables, and automated training workflows",
    ],
    "closing_name": "Robert Myroniuk",
    "closing_title": "Senior Product Management \u2013 Artificial Intelligence",
    "modules": [
        {
            "number": "1",
            "name": "Getting Started with AI Core & AI Launchpad",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This foundational session introduces SAP AI Core as the enterprise-grade runtime "
                "for executing AI training workloads and SAP AI Launchpad as the operational control "
                "plane for managing the full AI model lifecycle on SAP BTP."
            ),
            "summary_description": (
                "Getting Started: introduces SAP AI Core as the enterprise-grade training "
                "runtime and SAP AI Launchpad as the operational control plane, establishing "
                "the environment foundation \u2014 resource groups, AI API connectivity, and BTP "
                "entitlements \u2014 required for all subsequent model training workloads."
            ),
            "overview": (
                "This session introduces SAP AI Core as the scalable runtime for AI model "
                "training and SAP AI Launchpad as the unified operational UI for managing "
                "scenarios, executables, executions, artifacts, and deployments. Participants "
                "gain a clear understanding of AI Core\u2019s core components and how resource "
                "groups provide multi-tenant isolation, establishing environment readiness as "
                "a prerequisite for all subsequent training modules."
            ),
            "topics": [
                "SAP AI Core architecture: scenarios, executables, artifacts, executions, and deployments",
                "SAP AI Launchpad as the operational control plane and lifecycle management UI",
                "Resource groups: isolation, multi-tenancy, and role-based access control",
                "The AI API: programmatic access to training and deployment operations",
                "Connecting AI Core to SAP Object Store and SAP Cloud Identity Services",
                "Environment readiness checklist for model training workloads on SAP BTP",
            ],
            "core_capabilities": (
                "Participants learn to configure SAP AI Core resource groups, connect "
                "SAP AI Launchpad, and authenticate with the AI API. The session covers "
                "BTP entitlement validation, secure connectivity to SAP Object Store, and "
                "the relationship between AI Core scenarios, executables, and the execution "
                "lifecycle \u2014 leaving participants with a fully configured, training-ready environment."
            ),
            "core_capability_bullets": [
                "Configure SAP AI Core resource groups and manage role-based access",
                "Connect SAP AI Launchpad to AI Core and navigate the operational UI",
                "Authenticate and interact with the AI API for lifecycle operations",
                "Validate BTP entitlements and service dependencies for training readiness",
                "Establish connectivity between AI Core and SAP Object Store",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Cloud Identity Services",
                "SAP BTP Cockpit",
            ],
            "services_optional": [
                "SAP Object Store Service",
            ],
            "time_allocation": "~ 2 Hours",
            "session_duration": "1-2 Hours",
        },
        {
            "number": "2",
            "name": "Dataset Preparation & Artifact Management",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This session focuses on preparing and structuring enterprise data for LLM "
                "fine-tuning, storing datasets securely in SAP Object Store, and registering "
                "them as versioned artifacts within SAP AI Core."
            ),
            "summary_description": (
                "Dataset & Artifacts: covers structuring enterprise data for LLM fine-tuning, "
                "uploading datasets to SAP Object Store, and registering them as versioned, "
                "auditable artifacts within SAP AI Core to support reproducible and governed "
                "model training pipelines."
            ),
            "overview": (
                "This session prepares participants to structure and manage enterprise data "
                "for LLM fine-tuning, covering accepted data formats, quality requirements, "
                "and preprocessing considerations. Participants learn how to store training "
                "datasets in SAP Object Store, register them as versioned AI Core artifacts, "
                "and manage artifact dependencies to support reproducible, auditable, and "
                "compliant model training workflows."
            ),
            "topics": [
                "Training data formats for LLM fine-tuning: instruction tuning, chat format, and JSONL",
                "Data preprocessing: cleaning, tokenization considerations, and format validation",
                "Configuring SAP Object Store for secure, structured dataset storage",
                "Registering training datasets as versioned artifacts via SAP AI Core and the AI API",
                "Artifact lifecycle management: creation, versioning, and deprecation in SAP AI Launchpad",
                "Data governance and access control for sensitive enterprise training data",
            ],
            "core_capabilities": (
                "Participants gain hands-on understanding of formatting datasets for LLM "
                "fine-tuning (JSONL, instruction pairs, chat format), configuring SAP Object "
                "Store for secure storage, and registering dataset artifacts via the AI API "
                "and SAP AI Launchpad. The session covers artifact dependency management and "
                "access controls to ensure sensitive training data is governed and traceable."
            ),
            "core_capability_bullets": [
                "Format and validate training datasets for LLM fine-tuning (JSONL, instruction pairs, chat format)",
                "Configure SAP Object Store buckets and manage secure dataset uploads",
                "Register and version training datasets as AI Core artifacts via the AI API",
                "Manage artifact lifecycles and dependencies in SAP AI Launchpad",
                "Apply data access controls and governance policies for sensitive training data",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Object Store Service",
                "SAP Cloud Identity Services",
            ],
            "services_optional": [
                "SAP HANA Cloud",
                "SAP Integration Suite",
            ],
            "time_allocation": "~ 4 Hours",
            "session_duration": "2-4 Hours",
        },
        {
            "number": "3",
            "name": "Building & Configuring Training Pipelines",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This session guides participants through designing and configuring SAP AI Core "
                "training pipelines \u2014 including executable definitions, containerized fine-tuning "
                "code, and leading techniques such as LoRA and instruction tuning."
            ),
            "summary_description": (
                "Training Pipelines: guides participants through defining AI Core executable "
                "schemas, containerizing fine-tuning code, and configuring LoRA and "
                "instruction tuning pipelines for repeatable, governed model training "
                "on SAP BTP."
            ),
            "overview": (
                "This session guides participants through designing and configuring SAP AI Core "
                "training pipelines \u2014 the executables that orchestrate model training on "
                "SAP BTP. Participants learn to containerize fine-tuning code, define "
                "AI Core-compatible executable schemas, and apply techniques including LoRA, "
                "QLoRA, and instruction tuning within structured, governed pipeline configurations."
            ),
            "topics": [
                "AI Core executables: structure, schema definition, and registration within scenarios",
                "Containerizing fine-tuning code with Docker for SAP AI Core compatibility",
                "Fine-tuning techniques: LoRA, QLoRA, and instruction tuning for enterprise LLMs",
                "Hyperparameter configuration: learning rate, batch size, epochs, and model-specific settings",
                "Creating and managing training configurations in SAP AI Launchpad",
                "Parameterizing pipelines for reuse across models, datasets, and environments",
            ],
            "core_capabilities": (
                "Participants build executable templates, define pipeline steps for data loading, "
                "fine-tuning, and artifact export, and create launch-ready training configurations "
                "in SAP AI Launchpad. The session covers containerization of fine-tuning frameworks "
                "such as Hugging Face PEFT, hyperparameter configuration, and parameterizing "
                "executables for reuse across models and datasets."
            ),
            "core_capability_bullets": [
                "Define and register AI Core executable schemas within training scenarios",
                "Containerize fine-tuning code and push images to a BTP-compatible container registry",
                "Apply LoRA and QLoRA fine-tuning techniques using Hugging Face PEFT and Transformers",
                "Configure hyperparameters and create launch-ready training configurations in AI Launchpad",
                "Parameterize executable templates for reuse across models and datasets",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Object Store Service",
                "SAP BTP, Kyma Runtime (Container Registry)",
            ],
            "services_optional": [
                "SAP Business Application Studio",
                "SAP BTP, Cloud Foundry Runtime",
            ],
            "time_allocation": "~ 8 Hours",
            "session_duration": "1-2 Hours",
        },
        {
            "number": "4",
            "name": "Training Execution, Monitoring & Iteration",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This session covers launching and managing model training executions in "
                "SAP AI Core, monitoring training metrics and logs through SAP AI Launchpad, "
                "and iteratively refining configurations based on results."
            ),
            "summary_description": (
                "Execution & Monitoring: covers launching training runs via SAP AI Launchpad "
                "and the AI API, streaming real-time logs, interpreting training metrics and "
                "loss curves, and iteratively refining configurations to progressively "
                "improve model quality."
            ),
            "overview": (
                "This session covers launching and managing model training executions within "
                "SAP AI Core. Participants learn how to submit runs via SAP AI Launchpad and "
                "the AI API, monitor execution status and logs in real time, interpret training "
                "metrics, and iteratively refine configurations based on results. Common "
                "failure scenarios, resource management, and debugging approaches are "
                "addressed throughout."
            ),
            "topics": [
                "Launching training executions from SAP AI Launchpad and programmatically via the AI API",
                "Monitoring execution status, streaming logs, and resource utilization in real time",
                "Interpreting training metrics: loss curves, evaluation scores, and convergence indicators",
                "Debugging execution failures: root cause analysis, configuration adjustments, and restarts",
                "Managing compute resource allocation, execution timeouts, and retry strategies",
                "Iterative refinement: adjusting hyperparameters and dataset composition based on outcomes",
            ],
            "core_capabilities": (
                "Participants manage the full execution lifecycle \u2014 submitting configurations, "
                "streaming logs, interpreting loss curves and evaluation metrics, and modifying "
                "configurations for subsequent training runs. The session covers execution "
                "history and audit trails in SAP AI Launchpad, capacity planning, and "
                "best practices for cost-effective training on SAP BTP infrastructure."
            ),
            "core_capability_bullets": [
                "Submit and manage training executions via SAP AI Launchpad and the AI API",
                "Monitor real-time execution logs, status, and compute resource utilization",
                "Interpret loss curves and evaluation metrics to assess training quality",
                "Debug and recover from execution failures through log analysis and configuration updates",
                "Maintain execution history and audit trails in SAP AI Launchpad",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Object Store Service",
            ],
            "services_optional": [
                "SAP Cloud ALM",
            ],
            "time_allocation": "~ 4 Hours",
            "session_duration": "2-4 Hours",
        },
        {
            "number": "5",
            "name": "Model Artifact Management, Versioning & Deployment",
            "button_name": "Model Artifact Management & Deployment",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This session covers registering trained model artifacts, managing versions, "
                "and deploying fine-tuned LLMs as production-ready inference endpoints within "
                "SAP AI Core, with integration into SAP Generative AI Hub."
            ),
            "summary_description": (
                "Model Deployment: addresses post-training artifact registration, model "
                "versioning, and deploying fine-tuned LLMs as REST inference endpoints "
                "in SAP AI Core, with integration into SAP Generative AI Hub for "
                "enterprise-wide consumption."
            ),
            "overview": (
                "This session covers the post-training lifecycle: registering trained model "
                "artifacts, managing versions, and deploying fine-tuned LLMs as production-ready "
                "inference endpoints within SAP AI Core. Participants learn to validate "
                "deployed endpoints, integrate them with SAP Generative AI Hub, and apply "
                "governance controls for model promotion and version rollback across environments."
            ),
            "topics": [
                "Registering trained model artifacts in SAP AI Core after successful training executions",
                "Model versioning: naming conventions, metadata tagging, and artifact lifecycle management",
                "Creating serving configurations and deployment specifications in SAP AI Launchpad",
                "Deploying fine-tuned LLMs as REST inference endpoints in SAP AI Core",
                "Integrating deployed models with SAP Generative AI Hub for enterprise-wide consumption",
                "Deployment validation: endpoint testing, response quality assessment, and latency benchmarking",
            ],
            "core_capabilities": (
                "Participants use SAP AI Launchpad and the AI API to register model artifacts, "
                "create deployment configurations referencing specific model versions, and manage "
                "serving deployment lifecycles. The session covers endpoint validation, "
                "integration with SAP Generative AI Hub, and deployment governance including "
                "approval workflows and version rollback procedures."
            ),
            "core_capability_bullets": [
                "Register and version trained model artifacts via SAP AI Launchpad and the AI API",
                "Create serving configurations and deploy fine-tuned LLMs as REST inference endpoints",
                "Integrate deployed models with SAP Generative AI Hub for unified enterprise access",
                "Validate endpoints through testing, response quality review, and latency benchmarking",
                "Apply deployment governance: approval workflows, version pinning, and rollback procedures",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Object Store Service",
                "SAP Generative AI Hub",
            ],
            "services_optional": [
                "SAP BTP Destination Service",
                "SAP Integration Suite",
            ],
            "time_allocation": "~ 4 Hours",
            "session_duration": "2-4 Hours",
        },
        {
            "number": "6",
            "name": "MLOps, Governance & Security",
            "slide_prefix": "SAP BTP Artificial Intelligence \u2013 ",
            "subtitle": (
                "This session establishes the governance, security, and operational framework "
                "for enterprise-scale AI model training on SAP BTP \u2014 covering role-based "
                "access control, compliance controls, MLOps practices, and model lifecycle "
                "governance."
            ),
            "summary_description": (
                "MLOps & Governance: establishes the access control, audit logging, model "
                "lineage tracking, and MLOps lifecycle patterns required to manage enterprise "
                "LLM training at scale on SAP BTP, with integration into SAP Cloud ALM "
                "for operational visibility and compliance."
            ),
            "overview": (
                "This session establishes the governance, security, and operational maturity "
                "required to manage AI model training at enterprise scale on SAP BTP. "
                "Participants learn to implement role-based access control in SAP AI Core "
                "resource groups, configure audit logging, apply MLOps lifecycle patterns, "
                "and integrate with SAP Cloud ALM for operational visibility and compliance "
                "aligned to SAP BTP security standards."
            ),
            "topics": [
                "Role-based access control (RBAC) in SAP AI Core resource groups and SAP AI Launchpad",
                "Securing training data: encryption, access policies, and data residency considerations",
                "Compliance and auditability: execution logs, artifact provenance, and model lineage",
                "MLOps lifecycle: pipeline reuse patterns and automated retraining strategies",
                "Model performance monitoring post-deployment: drift detection and evaluation approaches",
                "Governance frameworks for approving and promoting models through environments",
            ],
            "core_capabilities": (
                "Participants configure RBAC across AI Core resource groups, enable audit logging "
                "for training and deployment activities, and establish model lineage tracking for "
                "compliance. The session introduces MLOps maturity patterns \u2014 pipeline reuse, "
                "retraining strategies, and performance monitoring \u2014 along with data residency "
                "and compliance considerations specific to proprietary LLM training on SAP BTP."
            ),
            "core_capability_bullets": [
                "Configure RBAC and manage access policies across SAP AI Core resource groups",
                "Enable audit logging for training executions, artifact operations, and deployments",
                "Establish model lineage tracking and artifact provenance for compliance and auditability",
                "Apply MLOps patterns: pipeline reuse, automated retraining triggers, and model versioning",
                "Integrate with SAP Cloud ALM for operational monitoring and governance visibility",
            ],
            "services": [
                "SAP AI Core",
                "SAP AI Launchpad",
                "SAP Cloud Identity Services",
                "SAP BTP Cockpit",
                "SAP Cloud ALM",
            ],
            "services_optional": [
                "SAP Datasphere",
                "SAP Integration Suite",
            ],
            "time_allocation": "~ 2 Hours",
            "session_duration": "1-2 Hours",
        },
    ],
}
