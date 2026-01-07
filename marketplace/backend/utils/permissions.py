"""
Custom permission classes for the marketplace.
"""

from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """Permission class to check if user owns the object."""
    
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsTechnician(permissions.BasePermission):
    """Permission class to check if user is a technician."""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_technician


class IsCustomer(permissions.BasePermission):
    """Permission class to check if user is a customer."""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_customer


class IsVerifiedTechnician(permissions.BasePermission):
    """Permission class to check if user is a verified technician."""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.is_technician and
            request.user.is_verified
        )


class IsVerifiedCustomer(permissions.BasePermission):
    """Permission class to check if user is a verified customer."""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.is_customer and
            request.user.is_verified
        )


class IsAdminOrOwner(permissions.BasePermission):
    """Permission class to check if user is admin or owner."""
    
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.user == request.user


class IsServiceProvider(permissions.BasePermission):
    """Permission class for service providers."""
    
    def has_object_permission(self, request, view, obj):
        # For service requests
        if hasattr(obj, 'customer'):
            return obj.customer == request.user
        # For bids
        elif hasattr(obj, 'technician'):
            return obj.technician == request.user
        return False


class CanViewServiceRequest(permissions.BasePermission):
    """Permission class to check if user can view service request."""
    
    def has_object_permission(self, request, view, obj):
        # Customer can view their own service requests
        if obj.customer == request.user:
            return True
        
        # Technicians can view published service requests
        if request.user.is_technician and obj.status == 'published':
            return True
        
        # Admin can view all service requests
        return request.user.is_staff


class CanBidOnService(permissions.BasePermission):
    """Permission class to check if user can bid on service."""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.is_technician and
            request.user.is_verified
        )


class CanAcceptBid(permissions.BasePermission):
    """Permission class to check if user can accept bid."""
    
    def has_object_permission(self, request, view, obj):
        # Only customer who created the service request can accept bids
        return obj.service_request.customer == request.user