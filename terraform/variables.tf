variable "aws_region" {
  default = "eu-west-1"
}

variable "s3_bucket_name" {
  default = "fpl-raw-data-bucket"
}

variable "ami_id" {
  default = "ami-0e9085e60087ce171" # Ubuntu 22.04 eu-west-1
}

variable "key_name" {
  description = "Name of your AWS key pair"
}
