from django.http import JsonResponse

def complete_api_schema_view(request):
    """Complete OpenAPI schema with all endpoints and fields"""
    
    schema = {
        "openapi": "3.0.0",
        "info": {
            "title": "Job Board API - Complete Specification",
            "version": "v1",
            "description": "A comprehensive job board backend API with complete endpoint documentation including all fields and parameters.",
            "contact": {"email": "contact@jobboard.com"},
            "license": {"name": "MIT License"}
        },
        "servers": [{"url": request.build_absolute_uri('/').rstrip('/'), "description": "API Server"}],
        "paths": {
            # AUTHENTICATION ENDPOINTS
            "/api/auth/register/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "User Registration",
                    "description": "Register a new user account with complete profile information",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["username", "email", "password", "password_confirm"],
                                    "properties": {
                                        "username": {"type": "string", "minLength": 1, "maxLength": 150, "example": "johndoe"},
                                        "email": {"type": "string", "format": "email", "example": "john@example.com"},
                                        "password": {"type": "string", "minLength": 8, "example": "securepassword123"},
                                        "password_confirm": {"type": "string", "minLength": 8, "example": "securepassword123"},
                                        "first_name": {"type": "string", "maxLength": 150, "example": "John"},
                                        "last_name": {"type": "string", "maxLength": 150, "example": "Doe"},
                                        "phone_number": {"type": "string", "maxLength": 15, "example": "+1234567890"},
                                        "address": {"type": "string", "example": "123 Main St, City, State"},
                                        "bio": {"type": "string", "example": "Software developer with 5 years experience"},
                                        "date_of_birth": {"type": "string", "format": "date", "example": "1990-01-01"},
                                        "role": {"type": "string", "enum": ["user", "admin"], "default": "user"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {"description": "User registered successfully", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/AuthResponse"}}}},
                        "400": {"description": "Invalid registration data"}
                    }
                }
            },
            "/api/auth/login/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "User Login",
                    "description": "Authenticate user and return JWT tokens",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["username", "password"],
                                    "properties": {
                                        "username": {"type": "string", "example": "johndoe"},
                                        "password": {"type": "string", "example": "securepassword123"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Login successful", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/AuthResponse"}}}},
                        "400": {"description": "Invalid credentials"}
                    }
                }
            },
            "/api/auth/logout/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "User Logout",
                    "description": "Logout user and blacklist refresh token",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["refresh_token"],
                                    "properties": {"refresh_token": {"type": "string"}}
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Logout successful"},
                        "400": {"description": "Invalid token"}
                    }
                }
            },
            "/api/auth/refresh/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "Refresh JWT Token",
                    "description": "Refresh access token using refresh token",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["refresh"],
                                    "properties": {"refresh": {"type": "string"}}
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Token refreshed successfully"},
                        "401": {"description": "Invalid refresh token"}
                    }
                }
            },
            "/api/auth/profile/": {
                "get": {
                    "tags": ["User Profile"],
                    "summary": "Get User Profile",
                    "description": "Retrieve current user's profile information",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {"description": "User profile", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/UserProfile"}}}},
                        "401": {"description": "Authentication required"}
                    }
                },
                "patch": {
                    "tags": ["User Profile"],
                    "summary": "Update User Profile",
                    "description": "Update current user's profile information",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "first_name": {"type": "string", "maxLength": 150},
                                        "last_name": {"type": "string", "maxLength": 150},
                                        "email": {"type": "string", "format": "email"},
                                        "phone_number": {"type": "string", "maxLength": 15},
                                        "address": {"type": "string"},
                                        "profile_picture": {"type": "string"},
                                        "bio": {"type": "string"},
                                        "date_of_birth": {"type": "string", "format": "date"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Profile updated successfully"},
                        "400": {"description": "Invalid data"}
                    }
                }
            },
            "/api/auth/change-password/": {
                "put": {
                    "tags": ["User Profile"],
                    "summary": "Change Password",
                    "description": "Change user's password",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["old_password", "new_password", "new_password_confirm"],
                                    "properties": {
                                        "old_password": {"type": "string"},
                                        "new_password": {"type": "string", "minLength": 8},
                                        "new_password_confirm": {"type": "string", "minLength": 8}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Password changed successfully"},
                        "400": {"description": "Invalid password data"}
                    }
                }
            },
            
            # ADMIN USER MANAGEMENT
            "/api/auth/admin/users/": {
                "get": {
                    "tags": ["Admin - Users"],
                    "summary": "List All Users (Admin)",
                    "description": "Get list of all users (Admin only)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "page", "in": "query", "schema": {"type": "integer"}, "description": "Page number"},
                        {"name": "page_size", "in": "query", "schema": {"type": "integer"}, "description": "Items per page"}
                    ],
                    "responses": {
                        "200": {"description": "List of users"},
                        "403": {"description": "Admin access required"}
                    }
                }
            },
            "/api/auth/admin/users/{id}/": {
                "get": {
                    "tags": ["Admin - Users"],
                    "summary": "Get User Details (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "User details"}, "404": {"description": "User not found"}}
                },
                "patch": {
                    "tags": ["Admin - Users"],
                    "summary": "Update User (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/UserUpdate"}}}},
                    "responses": {"200": {"description": "User updated"}}
                },
                "delete": {
                    "tags": ["Admin - Users"],
                    "summary": "Delete User (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"204": {"description": "User deleted"}}
                }
            },
            
            # JOB CATEGORIES
            "/api/jobs/categories/": {
                "get": {
                    "tags": ["Job Categories"],
                    "summary": "List Job Categories",
                    "description": "Get list of all active job categories",
                    "responses": {
                        "200": {"description": "List of categories", "content": {"application/json": {"schema": {"type": "array", "items": {"$ref": "#/components/schemas/Category"}}}}}
                    }
                },
                "post": {
                    "tags": ["Job Categories"],
                    "summary": "Create Job Category (Admin)",
                    "description": "Create a new job category (Admin only)",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["name"],
                                    "properties": {
                                        "name": {"type": "string", "maxLength": 100, "example": "Software Development"},
                                        "description": {"type": "string", "example": "Programming and software development jobs"},
                                        "icon": {"type": "string", "maxLength": 50, "example": "code"},
                                        "color": {"type": "string", "maxLength": 7, "example": "#007bff"},
                                        "is_active": {"type": "boolean", "default": True}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {"description": "Category created successfully"},
                        "403": {"description": "Admin access required"}
                    }
                }
            },
            "/api/jobs/categories/{id}/": {
                "get": {
                    "tags": ["Job Categories"],
                    "summary": "Get Category Details",
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "Category details", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Category"}}}}}
                },
                "patch": {
                    "tags": ["Job Categories"],
                    "summary": "Update Category (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/CategoryUpdate"}}}},
                    "responses": {"200": {"description": "Category updated"}}
                },
                "delete": {
                    "tags": ["Job Categories"],
                    "summary": "Delete Category (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"204": {"description": "Category deleted"}}
                }
            },
            
            # JOB MANAGEMENT
            "/api/jobs/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "List Jobs",
                    "description": "Get paginated list of active jobs with filtering options",
                    "parameters": [
                        {"name": "search", "in": "query", "schema": {"type": "string"}, "description": "Search in title, company, description"},
                        {"name": "category", "in": "query", "schema": {"type": "integer"}, "description": "Filter by category ID"},
                        {"name": "employment_type", "in": "query", "schema": {"type": "string", "enum": ["full-time", "part-time", "contract", "internship", "freelance"]}, "description": "Filter by employment type"},
                        {"name": "experience_level", "in": "query", "schema": {"type": "string", "enum": ["entry", "mid", "senior", "executive"]}, "description": "Filter by experience level"},
                        {"name": "location", "in": "query", "schema": {"type": "string"}, "description": "Filter by location"},
                        {"name": "is_remote", "in": "query", "schema": {"type": "boolean"}, "description": "Filter remote jobs"},
                        {"name": "salary_min", "in": "query", "schema": {"type": "number"}, "description": "Minimum salary filter"},
                        {"name": "salary_max", "in": "query", "schema": {"type": "number"}, "description": "Maximum salary filter"},
                        {"name": "page", "in": "query", "schema": {"type": "integer"}, "description": "Page number"},
                        {"name": "ordering", "in": "query", "schema": {"type": "string"}, "description": "Order by: created_at, salary_min, salary_max, views_count, applications_count"}
                    ],
                    "responses": {
                        "200": {"description": "Paginated list of jobs", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/PaginatedJobList"}}}}
                    }
                },
                "post": {
                    "tags": ["Jobs"],
                    "summary": "Create Job (Admin)",
                    "description": "Create a new job posting (Admin only)",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["title", "company", "location", "category", "description", "requirements", "responsibilities"],
                                    "properties": {
                                        "title": {"type": "string", "maxLength": 200, "example": "Senior Python Developer"},
                                        "company": {"type": "string", "maxLength": 200, "example": "TechCorp Inc"},
                                        "location": {"type": "string", "maxLength": 200, "example": "San Francisco, CA"},
                                        "category": {"type": "integer", "example": 1},
                                        "employment_type": {"type": "string", "enum": ["full-time", "part-time", "contract", "internship", "freelance"], "default": "full-time"},
                                        "experience_level": {"type": "string", "enum": ["entry", "mid", "senior", "executive"], "default": "entry"},
                                        "salary_min": {"type": "number", "format": "decimal", "example": 80000},
                                        "salary_max": {"type": "number", "format": "decimal", "example": 120000},
                                        "salary_currency": {"type": "string", "maxLength": 3, "default": "USD"},
                                        "is_salary_negotiable": {"type": "boolean", "default": False},
                                        "description": {"type": "string", "example": "We are looking for an experienced Python developer..."},
                                        "requirements": {"type": "string", "example": "Python, Django, PostgreSQL, 5+ years experience"},
                                        "responsibilities": {"type": "string", "example": "Develop and maintain web applications, mentor junior developers"},
                                        "benefits": {"type": "string", "example": "Health insurance, 401k, remote work options"},
                                        "application_deadline": {"type": "string", "format": "date", "example": "2024-12-31"},
                                        "is_remote": {"type": "boolean", "default": False},
                                        "is_active": {"type": "boolean", "default": True}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {"description": "Job created successfully"},
                        "403": {"description": "Admin access required"}
                    }
                }
            },
            "/api/jobs/{id}/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "Get Job Details",
                    "description": "Get detailed information about a specific job (increments view count)",
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {
                        "200": {"description": "Job details", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/JobDetail"}}}},
                        "404": {"description": "Job not found"}
                    }
                },
                "patch": {
                    "tags": ["Jobs"],
                    "summary": "Update Job (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/JobUpdate"}}}},
                    "responses": {"200": {"description": "Job updated"}}
                },
                "delete": {
                    "tags": ["Jobs"],
                    "summary": "Delete Job (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"204": {"description": "Job deleted"}}
                }
            },
            "/api/jobs/search/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "Advanced Job Search",
                    "description": "Advanced job search with multiple filters and sorting options",
                    "parameters": [
                        {"name": "search", "in": "query", "schema": {"type": "string"}, "description": "Search in title, company, description, requirements"},
                        {"name": "location", "in": "query", "schema": {"type": "string"}, "description": "Filter by location"},
                        {"name": "category", "in": "query", "schema": {"type": "integer"}, "description": "Filter by category ID"},
                        {"name": "employment_type", "in": "query", "schema": {"type": "string"}, "description": "Filter by employment type"},
                        {"name": "experience_level", "in": "query", "schema": {"type": "string"}, "description": "Filter by experience level"},
                        {"name": "is_remote", "in": "query", "schema": {"type": "boolean"}, "description": "Filter remote jobs"},
                        {"name": "salary_min", "in": "query", "schema": {"type": "number"}, "description": "Minimum salary"},
                        {"name": "salary_max", "in": "query", "schema": {"type": "number"}, "description": "Maximum salary"}
                    ],
                    "responses": {"200": {"description": "Search results"}}
                }
            },
            "/api/jobs/statistics/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "Job Statistics",
                    "description": "Get comprehensive job statistics and analytics",
                    "responses": {
                        "200": {
                            "description": "Job statistics",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "total_jobs": {"type": "integer"},
                                            "active_jobs": {"type": "integer"},
                                            "remote_jobs": {"type": "integer"},
                                            "total_applications": {"type": "integer"},
                                            "total_categories": {"type": "integer"},
                                            "employment_type_breakdown": {"type": "object"},
                                            "experience_level_breakdown": {"type": "object"},
                                            "top_categories": {"type": "array", "items": {"$ref": "#/components/schemas/Category"}}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/jobs/{id}/apply/": {
                "post": {
                    "tags": ["Jobs"],
                    "summary": "Apply for Job",
                    "description": "Submit an application for a specific job",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}, "description": "Job ID"}
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "cover_letter": {"type": "string", "example": "I am very interested in this position..."},
                                        "resume": {"type": "string", "example": "Resume content or file path"},
                                        "portfolio_url": {"type": "string", "format": "uri", "example": "https://myportfolio.com"},
                                        "linkedin_url": {"type": "string", "format": "uri", "example": "https://linkedin.com/in/johndoe"},
                                        "github_url": {"type": "string", "format": "uri", "example": "https://github.com/johndoe"},
                                        "expected_salary": {"type": "number", "format": "decimal", "example": 75000},
                                        "available_start_date": {"type": "string", "format": "date", "example": "2024-02-01"},
                                        "is_remote_ok": {"type": "boolean", "default": False},
                                        "relocation_ok": {"type": "boolean", "default": False}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {"description": "Application submitted successfully"},
                        "400": {"description": "Invalid application data or duplicate application"},
                        "401": {"description": "Authentication required"},
                        "404": {"description": "Job not found"}
                    }
                }
            },
            "/api/jobs/admin/jobs/": {
                "get": {
                    "tags": ["Admin - Jobs"],
                    "summary": "List All Jobs (Admin)",
                    "description": "Get list of all jobs including inactive ones (Admin only)",
                    "security": [{"BearerAuth": []}],
                    "responses": {"200": {"description": "All jobs list"}}
                }
            },
            
            # APPLICATION MANAGEMENT
            "/api/applications/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "List Applications",
                    "description": "Get user's applications (or all applications for admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "status", "in": "query", "schema": {"type": "string", "enum": ["pending", "reviewing", "shortlisted", "interview", "accepted", "rejected", "withdrawn"]}, "description": "Filter by status"},
                        {"name": "job", "in": "query", "schema": {"type": "integer"}, "description": "Filter by job ID"},
                        {"name": "page", "in": "query", "schema": {"type": "integer"}, "description": "Page number"}
                    ],
                    "responses": {"200": {"description": "List of applications"}}
                },
                "post": {
                    "tags": ["Applications"],
                    "summary": "Submit Application",
                    "description": "Submit a job application",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["job", "cover_letter"],
                                    "properties": {
                                        "job": {"type": "integer", "example": 1},
                                        "cover_letter": {"type": "string", "example": "I am very interested in this position..."},
                                        "resume": {"type": "string", "example": "Resume content or file path"},
                                        "portfolio_url": {"type": "string", "format": "uri", "example": "https://myportfolio.com"},
                                        "linkedin_url": {"type": "string", "format": "uri", "example": "https://linkedin.com/in/johndoe"},
                                        "github_url": {"type": "string", "format": "uri", "example": "https://github.com/johndoe"},
                                        "expected_salary": {"type": "number", "format": "decimal", "example": 75000},
                                        "available_start_date": {"type": "string", "format": "date", "example": "2024-02-01"},
                                        "is_remote_ok": {"type": "boolean", "default": False},
                                        "relocation_ok": {"type": "boolean", "default": False}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {"description": "Application submitted successfully"},
                        "400": {"description": "Invalid application data or duplicate application"}
                    }
                }
            },
            "/api/applications/{id}/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "Get Application Details",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "Application details", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ApplicationDetail"}}}}}
                },
                "patch": {
                    "tags": ["Applications"],
                    "summary": "Update Application",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/ApplicationUpdate"}}}},
                    "responses": {"200": {"description": "Application updated"}}
                },
                "delete": {
                    "tags": ["Applications"],
                    "summary": "Delete Application",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"204": {"description": "Application deleted"}}
                }
            },
            "/api/applications/create/": {
                "post": {
                    "tags": ["Applications"],
                    "summary": "Create Application (Alternative Endpoint)",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/ApplicationCreate"}}}},
                    "responses": {"201": {"description": "Application created"}}
                }
            },
            "/api/applications/my-applications/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "Get My Applications",
                    "description": "Get current user's applications only",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "status", "in": "query", "schema": {"type": "string"}, "description": "Filter by status"},
                        {"name": "job", "in": "query", "schema": {"type": "integer"}, "description": "Filter by job ID"}
                    ],
                    "responses": {"200": {"description": "User's applications"}}
                }
            },
            "/api/applications/stats/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "Application Statistics",
                    "description": "Get application statistics (user's own or all for admin)",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "Application statistics",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "total_applications": {"type": "integer"},
                                            "pending_applications": {"type": "integer"},
                                            "accepted_applications": {"type": "integer"},
                                            "rejected_applications": {"type": "integer"},
                                            "status_breakdown": {"type": "object"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/applications/admin/": {
                "get": {
                    "tags": ["Admin - Applications"],
                    "summary": "List All Applications (Admin)",
                    "security": [{"BearerAuth": []}],
                    "responses": {"200": {"description": "All applications"}}
                }
            },
            "/api/applications/admin/{id}/": {
                "get": {
                    "tags": ["Admin - Applications"],
                    "summary": "Get Application Details (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "Application details"}}
                },
                "patch": {
                    "tags": ["Admin - Applications"],
                    "summary": "Update Application (Admin)",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "Application updated"}}
                }
            },
            "/api/applications/admin/{id}/status/": {
                "put": {
                    "tags": ["Admin - Applications"],
                    "summary": "Update Application Status (Admin)",
                    "description": "Update application status with admin notes and interview details",
                    "security": [{"BearerAuth": []}],
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["status"],
                                    "properties": {
                                        "status": {"type": "string", "enum": ["pending", "reviewing", "shortlisted", "interview", "accepted", "rejected", "withdrawn"]},
                                        "admin_notes": {"type": "string", "example": "Great candidate, excellent interview performance"},
                                        "interview_date": {"type": "string", "format": "date-time", "example": "2024-01-15T10:00:00Z"},
                                        "interview_location": {"type": "string", "maxLength": 200, "example": "Office Conference Room A"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Application status updated successfully"},
                        "403": {"description": "Admin access required"}
                    }
                }
            },
            
            # UTILITY ENDPOINTS
            "/health/": {
                "get": {
                    "tags": ["Utility"],
                    "summary": "Health Check",
                    "description": "Check if the API is running and healthy",
                    "responses": {
                        "200": {
                            "description": "API is healthy",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string", "example": "healthy"},
                                            "message": {"type": "string", "example": "Job Board Backend is running"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/test/": {
                "get": {
                    "tags": ["Utility"],
                    "summary": "Test Endpoint",
                    "description": "Simple test endpoint to verify API connectivity",
                    "responses": {
                        "200": {"description": "Test successful"}
                    }
                }
            }
        },
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "JWT token in format: Bearer <token>"
                }
            },
            "schemas": {
                "TokenPair": {
                    "type": "object",
                    "properties": {
                        "access": {"type": "string", "description": "Access token"},
                        "refresh": {"type": "string", "description": "Refresh token"}
                    }
                },
                "UserProfile": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "username": {"type": "string"},
                        "email": {"type": "string"},
                        "first_name": {"type": "string"},
                        "last_name": {"type": "string"},
                        "phone_number": {"type": "string"},
                        "address": {"type": "string"},
                        "profile_picture": {"type": "string"},
                        "bio": {"type": "string"},
                        "date_of_birth": {"type": "string", "format": "date"},
                        "role": {"type": "string"},
                        "created_at": {"type": "string", "format": "date-time"},
                        "updated_at": {"type": "string", "format": "date-time"}
                    }
                },
                "AuthResponse": {
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                        "user": {"$ref": "#/components/schemas/UserProfile"},
                        "tokens": {"$ref": "#/components/schemas/TokenPair"}
                    }
                },
                "Category": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "name": {"type": "string"},
                        "description": {"type": "string"},
                        "icon": {"type": "string"},
                        "color": {"type": "string"},
                        "is_active": {"type": "boolean"},
                        "jobs_count": {"type": "integer"},
                        "created_at": {"type": "string", "format": "date-time"},
                        "updated_at": {"type": "string", "format": "date-time"}
                    }
                },
                "JobDetail": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "title": {"type": "string"},
                        "company": {"type": "string"},
                        "location": {"type": "string"},
                        "category": {"$ref": "#/components/schemas/Category"},
                        "employment_type": {"type": "string"},
                        "experience_level": {"type": "string"},
                        "salary_min": {"type": "number"},
                        "salary_max": {"type": "number"},
                        "salary_currency": {"type": "string"},
                        "is_salary_negotiable": {"type": "boolean"},
                        "salary_range": {"type": "string"},
                        "description": {"type": "string"},
                        "requirements": {"type": "string"},
                        "responsibilities": {"type": "string"},
                        "benefits": {"type": "string"},
                        "application_deadline": {"type": "string", "format": "date"},
                        "is_remote": {"type": "boolean"},
                        "is_active": {"type": "boolean"},
                        "posted_by": {"type": "string"},
                        "views_count": {"type": "integer"},
                        "applications_count": {"type": "integer"},
                        "created_at": {"type": "string", "format": "date-time"},
                        "updated_at": {"type": "string", "format": "date-time"}
                    }
                },
                "ApplicationCreate": {
                    "type": "object",
                    "required": ["job", "cover_letter"],
                    "properties": {
                        "job": {"type": "integer", "example": 1},
                        "cover_letter": {"type": "string", "example": "I am very interested in this position..."},
                        "resume": {"type": "string", "example": "Resume content or file path"},
                        "portfolio_url": {"type": "string", "format": "uri", "example": "https://myportfolio.com"},
                        "linkedin_url": {"type": "string", "format": "uri", "example": "https://linkedin.com/in/johndoe"},
                        "github_url": {"type": "string", "format": "uri", "example": "https://github.com/johndoe"},
                        "expected_salary": {"type": "number", "format": "decimal", "example": 75000},
                        "available_start_date": {"type": "string", "format": "date", "example": "2024-02-01"},
                        "is_remote_ok": {"type": "boolean", "default": False},
                        "relocation_ok": {"type": "boolean", "default": False}
                    }
                },
                "ApplicationDetail": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "job": {"type": "integer"},
                        "job_title": {"type": "string"},
                        "company": {"type": "string"},
                        "applicant": {"type": "integer"},
                        "applicant_name": {"type": "string"},
                        "applicant_email": {"type": "string"},
                        "status": {"type": "string"},
                        "cover_letter": {"type": "string"},
                        "resume": {"type": "string"},
                        "portfolio_url": {"type": "string"},
                        "linkedin_url": {"type": "string"},
                        "github_url": {"type": "string"},
                        "expected_salary": {"type": "number"},
                        "available_start_date": {"type": "string", "format": "date"},
                        "is_remote_ok": {"type": "boolean"},
                        "relocation_ok": {"type": "boolean"},
                        "admin_notes": {"type": "string"},
                        "interview_date": {"type": "string", "format": "date-time"},
                        "interview_location": {"type": "string"},
                        "reviewed_by": {"type": "integer"},
                        "reviewed_by_name": {"type": "string"},
                        "applied_at": {"type": "string", "format": "date-time"},
                        "updated_at": {"type": "string", "format": "date-time"},
                        "reviewed_at": {"type": "string", "format": "date-time"}
                    }
                },
                "ApplicationUpdate": {
                    "type": "object",
                    "properties": {
                        "cover_letter": {"type": "string"},
                        "resume": {"type": "string"},
                        "portfolio_url": {"type": "string", "format": "uri"},
                        "linkedin_url": {"type": "string", "format": "uri"},
                        "github_url": {"type": "string", "format": "uri"},
                        "expected_salary": {"type": "number", "format": "decimal"},
                        "available_start_date": {"type": "string", "format": "date"},
                        "is_remote_ok": {"type": "boolean"},
                        "relocation_ok": {"type": "boolean"}
                    }
                },
                "UserUpdate": {
                    "type": "object",
                    "properties": {
                        "first_name": {"type": "string", "maxLength": 150},
                        "last_name": {"type": "string", "maxLength": 150},
                        "email": {"type": "string", "format": "email"},
                        "phone_number": {"type": "string", "maxLength": 15},
                        "address": {"type": "string"},
                        "profile_picture": {"type": "string"},
                        "bio": {"type": "string"},
                        "date_of_birth": {"type": "string", "format": "date"},
                        "role": {"type": "string", "enum": ["user", "admin"]},
                        "is_active": {"type": "boolean"}
                    }
                },
                "CategoryUpdate": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "maxLength": 100},
                        "description": {"type": "string"},
                        "icon": {"type": "string", "maxLength": 50},
                        "color": {"type": "string", "maxLength": 7},
                        "is_active": {"type": "boolean"}
                    }
                },
                "JobUpdate": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "maxLength": 200},
                        "company": {"type": "string", "maxLength": 200},
                        "location": {"type": "string", "maxLength": 200},
                        "category": {"type": "integer"},
                        "employment_type": {"type": "string", "enum": ["full-time", "part-time", "contract", "internship", "freelance"]},
                        "experience_level": {"type": "string", "enum": ["entry", "mid", "senior", "executive"]},
                        "salary_min": {"type": "number", "format": "decimal"},
                        "salary_max": {"type": "number", "format": "decimal"},
                        "salary_currency": {"type": "string", "maxLength": 3},
                        "is_salary_negotiable": {"type": "boolean"},
                        "description": {"type": "string"},
                        "requirements": {"type": "string"},
                        "responsibilities": {"type": "string"},
                        "benefits": {"type": "string"},
                        "application_deadline": {"type": "string", "format": "date"},
                        "is_remote": {"type": "boolean"},
                        "is_active": {"type": "boolean"}
                    }
                },
                "PaginatedJobList": {
                    "type": "object",
                    "properties": {
                        "count": {"type": "integer"},
                        "next": {"type": "string", "nullable": True},
                        "previous": {"type": "string", "nullable": True},
                        "results": {"type": "array", "items": {"$ref": "#/components/schemas/JobDetail"}}
                    }
                }
            }
        }
    }
    
    return JsonResponse(schema, content_type='application/openapi+json')
