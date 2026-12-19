resource "azurerm_resource_group" "rg" {
  name     = "rg-shared-sentinel-ase-01"
  location = "australia east"
  tags     = local.tags
}