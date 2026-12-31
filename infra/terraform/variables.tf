variable "subscription_id" {
  type = string
}
variable "name" {
  type    = string
  default = "aiflow-dev"
}
variable "location" {
  type    = string
  default = "eastus"
}
variable "registry_name" {
  type = string
  validation {
    condition     = can(regex("^[a-zA-Z0-9]{5,50}$", var.registry_name))
    error_message = "Registry name must contain 5-50 alphanumeric characters."
  }
}
