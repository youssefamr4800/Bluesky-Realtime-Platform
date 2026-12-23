
provider "aws" {
  region  = "eu-north-1"
  profile = "bluesky-dev"

  default_tags {
    tags = {
      Project     = "Bluesky-Realtime-Platform"
      Environment = "dev"
      ManagedBy   = "Terraform"
    }
  }
}
