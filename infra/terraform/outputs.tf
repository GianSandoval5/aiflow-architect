output "registry_login_server" {
  value = azurerm_container_registry.main.login_server
}
output "cluster_name" {
  value = azurerm_kubernetes_cluster.main.name
}
output "resource_group" {
  value = azurerm_resource_group.main.name
}
