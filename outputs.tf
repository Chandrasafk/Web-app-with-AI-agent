output "ec2_public_ip" {
  value = aws_eip.app_eip.public_ip
}

output "rds_address" {
  value = aws_db_instance.main.address
}