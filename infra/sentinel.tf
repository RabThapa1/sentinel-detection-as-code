// Onboarding a sentinel to a log analytics workspace

resource "azurerm_sentinel_log_analytics_workspace_onboarding" "sentinel" {
  workspace_id = azurerm_log_analytics_workspace.la.id
}