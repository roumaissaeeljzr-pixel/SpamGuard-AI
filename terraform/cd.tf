resource "azurerm_user_assigned_identity" "github" {
  name                = "id-spamguard-github"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
}

resource "azurerm_federated_identity_credential" "github" {
  name                      = "github-main"
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = "repo:roumaissaeeljzr-pixel@284221855/SpamGuard-AI@1511769393:ref:refs/heads/main"
}

resource "azurerm_role_assignment" "github" {
  scope                            = azurerm_linux_virtual_machine.main.id
  role_definition_name             = "Virtual Machine Contributor"
  principal_id                     = azurerm_user_assigned_identity.github.principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

output "github_azure_client_id" {
  value = azurerm_user_assigned_identity.github.client_id
}

output "github_azure_tenant_id" {
  value = azurerm_user_assigned_identity.github.tenant_id
}
