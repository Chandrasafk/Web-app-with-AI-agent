variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "az_a" {
  type    = string
  default = "us-east-1a"
}

variable "az_b" {
  type    = string
  default = "us-east-1b"
}

variable "project_name" {
  description = "Letters, digits and hyphens; start with a letter"
  type        = string
  default     = "taskmanager"
}

variable "instance_type" {
  type    = string
  default = "t3.micro"
}

variable "key_pair_name" {
  description = "Existing EC2 key pair in this region"
  type        = string
}

variable "compose_version" {
  type    = string
  default = "v2.29.7"
}

variable "db_instance_class" {
  type    = string
  default = "db.t3.micro"
}

variable "db_name" {
  type    = string
}

variable "db_username" {
  type    = string
}

variable "db_password" {
  type        = string
  sensitive   = true
}