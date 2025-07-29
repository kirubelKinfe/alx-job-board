from django.http import HttpResponse, JsonResponse
from django.template import Template, Context
from drf_yasg import openapi
from rest_framework import status

# Custom Swagger UI view
def custom_swagger_ui(request):
    """Custom Swagger UI view that explicitly loads the schema"""
    
    # Get the current domain dynamically
    current_domain = request.build_absolute_uri('/').rstrip('/')
    
    swagger_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Job Board API - Swagger UI</title>
        <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui.css" />
        <style>
            html {{ box-sizing: border-box; overflow: -moz-scrollbars-vertical; overflow-y: scroll; }}
            *, *:before, *:after {{ box-sizing: inherit; }}
            body {{ margin:0; background: #fafafa; }}
        </style>
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui-bundle.js"></script>
        <script src="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui-standalone-preset.js"></script>
        <script>
            window.onload = function() {{
                const ui = SwaggerUIBundle({{
                    url: '{current_domain}/api/schema/?format=openapi',
                    dom_id: '#swagger-ui',
                    deepLinking: true,
                    presets: [
                        SwaggerUIBundle.presets.apis,
                        SwaggerUIStandalonePreset
                    ],
                    plugins: [
                        SwaggerUIBundle.plugins.DownloadUrl
                    ],
                    layout: "StandaloneLayout",
                    validatorUrl: null,
                    oauth2RedirectUrl: window.location.origin + '/swagger/oauth2-redirect.html'
                }});
            }};
        </script>
    </body>
    </html>
    """
    
    return HttpResponse(swagger_html, content_type='text/html')

# Custom ReDoc view
def custom_redoc_view(request):
    """Custom ReDoc view that explicitly loads the schema"""
    
    # Get the current domain dynamically
    current_domain = request.build_absolute_uri('/').rstrip('/')
    
    redoc_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Job Board API - ReDoc</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
        <style>
            body {{ margin: 0; padding: 0; }}
        </style>
    </head>
    <body>
        <redoc spec-url='{current_domain}/api/schema/complete/?format=openapi'></redoc>
        <script src="https://cdn.jsdelivr.net/npm/redoc@2.1.3/bundles/redoc.standalone.js"></script>
    </body>
    </html>
    """
    
    return HttpResponse(redoc_html, content_type='text/html')

# Manual schema view
def manual_schema_view(request):
    """Manual schema view that explicitly defines all API endpoints"""
    
    schema = {
        "openapi": "3.0.0",
        "info": {
            "title": "Job Board API",
            "version": "v1",
            "description": "A comprehensive job board backend API with job posting, user management, and application tracking features.",
            "contact": {
                "email": "contact@jobboard.com"
            },
            "license": {
                "name": "BSD License"
            }
        },
        "servers": [
            {
                "url": request.build_absolute_uri('/').rstrip('/'),
                "description": "Production server"
            }
        ],
        "paths": {
            "/api/auth/register/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "User registration",
                    "description": "Register a new user account",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["username", "email", "password", "password_confirm"],
                                    "properties": {
                                        "username": {"type": "string", "minLength": 1, "maxLength": 150},
                                        "email": {"type": "string", "format": "email"},
                                        "password": {"type": "string", "minLength": 8},
                                        "password_confirm": {"type": "string", "minLength": 8},
                                        "first_name": {"type": "string", "maxLength": 150},
                                        "last_name": {"type": "string", "maxLength": 150},
                                        "phone_number": {"type": "string", "maxLength": 15},
                                        "address": {"type": "string"},
                                        "bio": {"type": "string"},
                                        "date_of_birth": {"type": "string", "format": "date"},
                                        "role": {"type": "string", "enum": ["user", "admin"], "default": "user"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "User registered successfully",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "message": {"type": "string"},
                                            "user": {"$ref": "#/components/schemas/UserProfile"},
                                            "tokens": {"$ref": "#/components/schemas/TokenPair"}
                                        }
                                    }
                                }
                            }
                        },
                        "400": {"description": "Invalid registration data"}
                    }
                }
            },
            "/api/auth/login/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "User login",
                    "description": "Authenticate user and return JWT tokens",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "username": {"type": "string"},
                                        "password": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Login successful",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "tokens": {
                                                "type": "object",
                                                "properties": {
                                                    "access": {"type": "string"},
                                                    "refresh": {"type": "string"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/auth/refresh/": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "Refresh JWT token",
                    "description": "Refresh access token using refresh token",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "refresh": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Token refreshed successfully"
                        }
                    }
                }
            },
            "/api/jobs/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "List jobs",
                    "description": "Get a list of all jobs with filtering and pagination",
                    "parameters": [
                        {"name": "search", "in": "query", "schema": {"type": "string"}},
                        {"name": "category", "in": "query", "schema": {"type": "integer"}},
                        {"name": "employment_type", "in": "query", "schema": {"type": "string"}},
                        {"name": "experience_level", "in": "query", "schema": {"type": "string"}},
                        {"name": "is_remote", "in": "query", "schema": {"type": "boolean"}},
                        {"name": "page", "in": "query", "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "200": {
                            "description": "List of jobs"
                        }
                    }
                },
                "post": {
                    "tags": ["Jobs"],
                    "summary": "Create job",
                    "description": "Create a new job posting (Admin only)",
                    "security": [{"Bearer": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "company": {"type": "string"},
                                        "location": {"type": "string"},
                                        "category": {"type": "integer"},
                                        "employment_type": {"type": "string"},
                                        "experience_level": {"type": "string"},
                                        "description": {"type": "string"},
                                        "requirements": {"type": "string"},
                                        "responsibilities": {"type": "string"},
                                        "benefits": {"type": "string"},
                                        "salary_min": {"type": "integer"},
                                        "salary_max": {"type": "integer"},
                                        "is_remote": {"type": "boolean"},
                                        "is_active": {"type": "boolean"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Job created successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        }
                    }
                }
            },
            "/api/jobs/{id}/": {
                "get": {
                    "tags": ["Jobs"],
                    "summary": "Get job details",
                    "description": "Get detailed information about a specific job",
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "200": {
                            "description": "Job details"
                        },
                        "404": {
                            "description": "Job not found"
                        }
                    }
                },
                "patch": {
                    "tags": ["Jobs"],
                    "summary": "Update job",
                    "description": "Update a job posting (Admin only)",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "company": {"type": "string"},
                                        "location": {"type": "string"},
                                        "category": {"type": "integer"},
                                        "employment_type": {"type": "string"},
                                        "experience_level": {"type": "string"},
                                        "description": {"type": "string"},
                                        "requirements": {"type": "string"},
                                        "responsibilities": {"type": "string"},
                                        "benefits": {"type": "string"},
                                        "salary_min": {"type": "integer"},
                                        "salary_max": {"type": "integer"},
                                        "is_remote": {"type": "boolean"},
                                        "is_active": {"type": "boolean"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Job updated successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        },
                        "404": {
                            "description": "Job not found"
                        }
                    }
                },
                "delete": {
                    "tags": ["Jobs"],
                    "summary": "Delete job",
                    "description": "Delete a job posting (Admin only)",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "204": {
                            "description": "Job deleted successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        },
                        "404": {
                            "description": "Job not found"
                        }
                    }
                }
            },
            "/api/jobs/categories/": {
                "get": {
                    "tags": ["Categories"],
                    "summary": "List categories",
                    "description": "Get a list of all job categories",
                    "responses": {
                        "200": {
                            "description": "List of categories"
                        }
                    }
                },
                "post": {
                    "tags": ["Categories"],
                    "summary": "Create category",
                    "description": "Create a new job category (Admin only)",
                    "security": [{"Bearer": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                        "description": {"type": "string"},
                                        "icon": {"type": "string"},
                                        "color": {"type": "string"},
                                        "is_active": {"type": "boolean"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Category created successfully"
                        }
                    }
                }
            },
            "/api/jobs/categories/{id}/": {
                "get": {
                    "tags": ["Categories"],
                    "summary": "Get category details",
                    "description": "Get detailed information about a specific category",
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "200": {
                            "description": "Category details"
                        },
                        "404": {
                            "description": "Category not found"
                        }
                    }
                },
                "patch": {
                    "tags": ["Categories"],
                    "summary": "Update category",
                    "description": "Update a job category (Admin only)",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                        "description": {"type": "string"},
                                        "icon": {"type": "string"},
                                        "color": {"type": "string"},
                                        "is_active": {"type": "boolean"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Category updated successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        },
                        "404": {
                            "description": "Category not found"
                        }
                    }
                },
                "delete": {
                    "tags": ["Categories"],
                    "summary": "Delete category",
                    "description": "Delete a job category (Admin only)",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "204": {
                            "description": "Category deleted successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        },
                        "404": {
                            "description": "Category not found"
                        }
                    }
                }
            },
            "/api/jobs/stats/": {
                "get": {
                    "tags": ["Statistics"],
                    "summary": "Get job statistics",
                    "description": "Get comprehensive job statistics",
                    "responses": {
                        "200": {
                            "description": "Job statistics"
                        }
                    }
                }
            },
            "/api/applications/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "List applications",
                    "description": "Get a list of job applications",
                    "security": [{"Bearer": []}],
                    "responses": {
                        "200": {
                            "description": "List of applications"
                        }
                    }
                },
                "post": {
                    "tags": ["Applications"],
                    "summary": "Create application",
                    "description": "Submit a job application",
                    "security": [{"Bearer": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "job": {"type": "integer"},
                                        "cover_letter": {"type": "string"},
                                        "resume": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Application submitted successfully"
                        },
                        "401": {
                            "description": "Authentication credentials were not provided"
                        },
                        "400": {
                            "description": "Invalid request data"
                        }
                    }
                }
            },
            "/api/applications/{id}/": {
                "get": {
                    "tags": ["Applications"],
                    "summary": "Get application details",
                    "description": "Get detailed information about a specific application",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "200": {
                            "description": "Application details"
                        },
                        "404": {
                            "description": "Application not found"
                        }
                    }
                },
                "patch": {
                    "tags": ["Applications"],
                    "summary": "Update application",
                    "description": "Update a job application (Admin only)",
                    "security": [{"Bearer": []}],
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "status": {"type": "string"},
                                        "notes": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Application updated successfully"
                        },
                        "403": {
                            "description": "Permission denied - Admin only"
                        },
                        "404": {
                            "description": "Application not found"
                        }
                    }
                }
            },
            "/health/": {
                "get": {
                    "tags": ["Health"],
                    "summary": "Health check",
                    "description": "Check if the API is running",
                    "responses": {
                        "200": {
                            "description": "API is healthy"
                        }
                    }
                }
            }
        },
        "components": {
            "securitySchemes": {
                "Bearer": {
                    "type": "apiKey",
                    "name": "Authorization",
                    "in": "header",
                    "description": "JWT token in format: Bearer <token>"
                }
            }
        }
    }
    
    return JsonResponse(schema, content_type='application/openapi+json') 