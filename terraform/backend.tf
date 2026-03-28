terraform {
  backend "s3" {
    bucket = "nneka-terraform-state-bucket"
    key    = "fpl-stats-app/terraform.tfstate"
    region = "eu-west-1"
  }
}
